"""
Main game class with pygame rendering and game logic
"""

import pygame
from board import Board
from pathlib import Path
import sys

class Button:
    """Simple button class"""
    def __init__(self, x, y, width, height, text, color=(200, 200, 200), text_color=(0, 0, 0)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False
    
    def draw(self, surface, font):
        """Draw the button"""
        color = tuple(min(c + 30, 255) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2)
        
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def is_clicked(self, pos):
        """Check if button is clicked"""
        return self.rect.collidepoint(pos)
    
    def update_hover(self, pos):
        """Update hover state"""
        self.hover = self.rect.collidepoint(pos)

class ChessGame:
    """Main chess game class"""
    
    # Display settings
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 800
    BOARD_SIZE = 800
    SQUARE_SIZE = BOARD_SIZE // 8
    PANEL_WIDTH = WINDOW_WIDTH - BOARD_SIZE
    FPS = 60
    
    # Colors
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    LIGHT_GRAY = (240, 240, 240)
    DARK_GRAY = (100, 100, 100)
    LIGHT_SQUARE = (240, 217, 181)
    DARK_SQUARE = (181, 136, 99)
    HIGHLIGHT_COLOR = (100, 200, 100)
    SELECTED_COLOR = (200, 100, 100)
    PANEL_COLOR = (220, 220, 220)
    
    def __init__(self, game_mode='pvp', player_color=None):
        """Initialize the chess game"""
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Chess 2D")
        self.clock = pygame.time.Clock()
        self.board = Board()
        self.font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 32)
        
        # Window state
        self.window_width = self.WINDOW_WIDTH
        self.window_height = self.WINDOW_HEIGHT
        
        # Calculate board position (centered horizontally, panel on right)
        self.panel_width = 400  # Fixed panel width
        self.board_x = max(0, (self.window_width - self.BOARD_SIZE - self.panel_width) // 2)
        self.panel_x = self.board_x + self.BOARD_SIZE
        
        # Load piece images
        self.piece_images = self._load_piece_images()
        
        # Game mode settings
        self.game_mode = game_mode  # 'pvp' or 'cpu'
        self.player_color = player_color  # None for PvP, 'white' or 'black' for CPU
        self.is_player_turn = True  # Track if it's the player's turn (only for CPU mode)
        self.board_flipped = False  # Whether to flip the board
        
        # If playing against CPU as black, flip the board
        if game_mode == 'cpu' and player_color == 'black':
            self.board_flipped = True
        
        # CPU AI setup
        self.cpu_ai = None
        if game_mode == 'cpu':
            from cpu_ai import ChessAI
            cpu_color = 'black' if player_color == 'white' else 'white'
            self.cpu_ai = ChessAI(cpu_color)
            self.cpu_move_delay = 0  # Delay counter for CPU moves
            self.cpu_move_delay_max = 60  # Frames to wait before CPU moves
        
        # Game state
        self.selected_piece = None  # (row, col) of selected piece
        self.valid_moves = []  # List of valid moves for selected piece
        self.current_player = 'white'  # Current player turn
        self.game_over = False
        self.winner = None
        self.in_check = False  # Track if king is in check
        self.pawn_promotion = None  # Track pending pawn promotion (row, col, color)
        
        # Move history for undo/redo
        self.move_history = []
        self.redo_history = []
        
        # Confirmation dialog
        self.confirmation_dialog = None
        
        # Create buttons
        self._create_buttons()
    
    def _create_buttons(self):
        """Create control buttons"""
        panel_x = self.panel_x + 15
        button_width = self.panel_width - 30
        button_height = 45
        button_y = 30
        spacing = 60
        
        self.buttons = {
            'undo': Button(panel_x, button_y, button_width, button_height, "Undo", (150, 200, 255)),
            'redo': Button(panel_x, button_y + spacing, button_width, button_height, "Redo", (150, 200, 255)),
            'restart': Button(panel_x, button_y + spacing * 2, button_width, button_height, "Restart", (255, 200, 100)),
            'quit': Button(panel_x, button_y + spacing * 3, button_width, button_height, "Quit", (255, 100, 100)),
        }
    
    def _load_piece_images(self):
        """Load all piece images from assets folder"""
        images = {}
        assets_dir = Path("assets")
        
        for color in ['white', 'black']:
            images[color] = {}
            for piece_type in ['pawn', 'knight', 'bishop', 'rook', 'queen', 'king']:
                try:
                    image_path = assets_dir / f"{color}_{piece_type}.png"
                    img = pygame.image.load(image_path)
                    # Scale image to fit square
                    img = pygame.transform.scale(img, (self.SQUARE_SIZE - 10, self.SQUARE_SIZE - 10))
                    images[color][piece_type] = img
                except Exception as e:
                    print(f"Warning: Could not load {color}_{piece_type}.png: {e}")
                    images[color][piece_type] = None
        
        return images
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            mouse_pos = pygame.mouse.get_pos()
            
            # Update button hover states
            for button in self.buttons.values():
                button.update_hover(mouse_pos)
            
            # Handle CPU moves
            if self.game_mode == 'cpu' and not self.game_over:
                if self.current_player != self.player_color:
                    # It's CPU's turn
                    self.cpu_move_delay += 1
                    if self.cpu_move_delay >= self.cpu_move_delay_max:
                        self._make_cpu_move()
                        self.cpu_move_delay = 0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    # Handle window resize
                    self.window_width = event.w
                    self.window_height = event.h
                    self.board_x = max(0, (self.window_width - self.BOARD_SIZE - self.panel_width) // 2)
                    self.panel_x = self.board_x + self.BOARD_SIZE
                    self._create_buttons()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.confirmation_dialog:
                        self._handle_confirmation(event.pos)
                    elif self.game_mode == 'pvp' or self.current_player == self.player_color:
                        # Only allow clicks if PvP or it's player's turn in CPU mode
                        self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.show_restart_confirmation()
            
            self.draw()
            self.clock.tick(self.FPS)
        
        pygame.quit()
    
    def handle_click(self, pos):
        """Handle mouse click events"""
        # Handle pawn promotion
        if self.pawn_promotion is not None:
            self._handle_promotion_click(pos)
            return
        
        # Check if clicking on buttons
        if self.buttons['undo'].is_clicked(pos):
            self.undo_move()
            return
        
        if self.buttons['redo'].is_clicked(pos):
            self.redo_move()
            return
        
        if self.buttons['restart'].is_clicked(pos):
            self.show_restart_confirmation()
            return
        
        if self.buttons['quit'].is_clicked(pos):
            self.show_quit_confirmation()
            return
        
        # Only handle board clicks if in game area
        if pos[0] < self.board_x or pos[0] >= self.board_x + self.BOARD_SIZE:
            return
        
        if pos[1] >= self.BOARD_SIZE:
            return
        
        if self.game_over:
            return
        
        # Convert screen coordinates to board coordinates
        screen_col = (pos[0] - self.board_x) // self.SQUARE_SIZE
        screen_row = pos[1] // self.SQUARE_SIZE
        
        # Flip if needed
        col = 7 - screen_col if self.board_flipped else screen_col
        row = 7 - screen_row if self.board_flipped else screen_row
        
        # Bounds checking
        if row < 0 or row >= 8 or col < 0 or col >= 8:
            return
        
        # If clicking on a valid move, make the move
        if (row, col) in self.valid_moves:
            self.make_move(self.selected_piece[0], self.selected_piece[1], row, col)
            self.selected_piece = None
            self.valid_moves = []
            if self.pawn_promotion is None:  # Only switch if no promotion pending
                self.switch_player()
            return
        
        # Select a piece
        piece = self.board.get_piece(row, col)
        if piece is not None and piece.color == self.current_player:
            self.selected_piece = (row, col)
            self.valid_moves = self.board.get_valid_moves(row, col)
        else:
            self.selected_piece = None
            self.valid_moves = []
    
    def _make_cpu_move(self):
        """Make a move for the CPU opponent"""
        if not self.cpu_ai or self.game_over or self.pawn_promotion is not None:
            return
        
        move = self.cpu_ai.get_best_move(self.board)
        
        if move is None:
            # No valid moves, game over (checkmate or stalemate)
            self.update_game_state()
            return
        
        from_pos, to_pos = move
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Make the move
        self.make_move(from_row, from_col, to_row, to_col)
        self.selected_piece = None
        self.valid_moves = []
        
        # Switch to player's turn
        if self.pawn_promotion is None:
            self.switch_player()
    
    def make_move(self, from_row, from_col, to_row, to_col):
        """Make a move and handle special cases"""
        piece = self.board.get_piece(from_row, from_col)
        captured = self.board.get_piece(to_row, to_col)
        
        # Check for en passant (pawn capture where destination is empty)
        is_en_passant = False
        en_passant_captured_pos = None
        en_passant_captured_piece = None
        
        if piece is not None and piece.piece_type == 'pawn':
            # En passant: diagonal move to empty square
            if to_col != from_col and captured is None:
                is_en_passant = True
                en_passant_captured_pos = (from_row, to_col)
                en_passant_captured_piece = self.board.get_piece(from_row, to_col)
        
        # Store castling rights before move
        castling_rights_before = {
            'white': self.board.castling_rights['white'].copy(),
            'black': self.board.castling_rights['black'].copy()
        }
        
        # Store castling/rook state before move
        rook_from = None
        rook_to = None
        rook_piece = None
        
        if piece is not None and piece.piece_type == 'king':
            # Check if this is a castling move
            if abs(to_col - from_col) == 2:
                # King-side castling
                if to_col == 6:
                    rook_piece = self.board.board[from_row][7]
                    rook_from = (from_row, 7)
                    rook_to = (from_row, 5)
                # Queen-side castling
                elif to_col == 2:
                    rook_piece = self.board.board[from_row][0]
                    rook_from = (from_row, 0)
                    rook_to = (from_row, 3)
        
        result = self.board.move_piece(from_row, from_col, to_row, to_col)
        
        if result is None:
            return
        
        # Clear redo history when a new move is made
        self.redo_history = []
        
        # Store move in history
        move_data = {
            'from': (from_row, from_col),
            'to': (to_row, to_col),
            'piece': piece,
            'captured': captured,
            'is_castling': rook_from is not None,
            'rook_from': rook_from,
            'rook_to': rook_to,
            'rook_piece': rook_piece,
            'castling_rights_before': castling_rights_before,
            'was_promotion': False,
            'promoted_to': None,
            'is_en_passant': is_en_passant,
            'en_passant_captured_pos': en_passant_captured_pos,
            'en_passant_captured_piece': en_passant_captured_piece,
            'player_move': self.current_player  # Track whose move this is
        }
        self.move_history.append(move_data)
        
        # Handle pawn promotion
        if result == 'promotion':
            self.pawn_promotion = (to_row, to_col, piece.color)
            return
        
        # Check game status after move
        self.update_game_state()
    
    def undo_move(self):
        """Undo the last move"""
        if not self.move_history:
            return
        
        # In CPU mode, undo 2 moves (CPU's response + player's move) to go back to player's turn
        if self.game_mode == 'cpu':
            if len(self.move_history) < 2:
                return  # Need at least 2 moves to undo in CPU mode
            
            # Undo CPU's move (was the last move made)
            cpu_move = self.move_history.pop()
            self.redo_history.append(cpu_move)
            self._restore_move(cpu_move)
            
            # Undo player's move (was before CPU's move)
            player_move = self.move_history.pop()
            self.redo_history.insert(0, player_move)
            self._restore_move(player_move)
            
            # Go back to player's turn (undo 2 switches)
            self.switch_player()
            self.switch_player()
        else:
            # In PvP mode, undo just one move
            move = self.move_history.pop()
            self.redo_history.append(move)
            self._restore_move(move)
            self.switch_player()
        
        self.selected_piece = None
        self.valid_moves = []
        self.pawn_promotion = None
        
        # Update game state
        self.in_check = self.board.is_in_check(self.current_player)
        self.game_over = False
        self.winner = None
    
    def _restore_move(self, move):
        """Helper function to restore board state from a move"""
        # Restore the board state
        from_row, from_col = move['from']
        to_row, to_col = move['to']
        
        # Restore the main piece
        self.board.board[from_row][from_col] = move['piece']
        self.board.board[to_row][to_col] = move['captured']
        
        # Restore en passant captured piece
        if move.get('is_en_passant') and move.get('en_passant_captured_piece'):
            ep_row, ep_col = move['en_passant_captured_pos']
            self.board.board[ep_row][ep_col] = move['en_passant_captured_piece']
        
        # Restore rook if castling
        if move.get('is_castling') and move['rook_from'] is not None:
            rook_from_row, rook_from_col = move['rook_from']
            rook_to_row, rook_to_col = move['rook_to']
            self.board.board[rook_from_row][rook_from_col] = move['rook_piece']
            self.board.board[rook_to_row][rook_to_col] = None
        
        # Restore castling rights
        if 'castling_rights_before' in move:
            self.board.castling_rights = move['castling_rights_before']
    
    def redo_move(self):
        """Redo the last undone move"""
        if not self.redo_history:
            return
        
        # In CPU mode, redo 2 moves (player's move + CPU's response)
        if self.game_mode == 'cpu':
            if len(self.redo_history) < 2:
                return  # Need at least 2 moves to redo in CPU mode
            
            # Redo player's move
            player_move = self.redo_history.pop(0)
            self.move_history.append(player_move)
            self._apply_move(player_move)
            self.switch_player()
            
            # Redo CPU's move
            cpu_move = self.redo_history.pop(0)
            self.move_history.append(cpu_move)
            self._apply_move(cpu_move)
            self.switch_player()
        else:
            # In PvP mode, redo just one move
            move = self.redo_history.pop()
            self.move_history.append(move)
            self._apply_move(move)
            self.switch_player()
        
        self.selected_piece = None
        self.valid_moves = []
        self.pawn_promotion = None
        
        # Update game state
        self.update_game_state()
    
    def _apply_move(self, move):
        """Helper function to apply a move to the board"""
        from_row, from_col = move['from']
        to_row, to_col = move['to']
        
        # Move the main piece
        self.board.board[to_row][to_col] = move['piece']
        self.board.board[from_row][from_col] = None
        
        # Handle en passant captured piece
        if move.get('is_en_passant') and move.get('en_passant_captured_pos'):
            ep_row, ep_col = move['en_passant_captured_pos']
            self.board.board[ep_row][ep_col] = None  # Remove captured pawn
        
        # Handle castling
        if move.get('is_castling') and move['rook_from'] is not None:
            rook_from_row, rook_from_col = move['rook_from']
            rook_to_row, rook_to_col = move['rook_to']
            self.board.board[rook_to_row][rook_to_col] = move['rook_piece']
            self.board.board[rook_from_row][rook_from_col] = None
        
        # Handle pawn promotion
        if move.get('was_promotion') and move.get('promoted_to'):
            self.board.promote_pawn(to_row, to_col, move['promoted_to'])
        
        # Restore castling rights from the saved state
        if 'castling_rights_before' in move:
            self.board.castling_rights = move['castling_rights_before'].copy()
    
    def _handle_promotion_click(self, pos):
        """Handle pawn promotion piece selection"""
        row, col, color = self.pawn_promotion
        
        # Promotion menu positions (using current window dimensions)
        promo_y = self.window_height // 2 - 100
        promo_width = 60
        promo_height = 60
        spacing = 80
        promo_x = self.window_width // 2 - 120
        
        pieces = ['queen', 'rook', 'bishop', 'knight']
        
        for i, piece_type in enumerate(pieces):
            rect = pygame.Rect(promo_x + i * spacing, promo_y, promo_width, promo_height)
            if rect.collidepoint(pos):
                # Get the original pawn piece before promotion
                pawn_piece = self.board.get_piece(row, col)
                
                # Promote the pawn
                self.board.promote_pawn(row, col, piece_type)
                
                # Store the promotion piece type in the last move
                if self.move_history:
                    self.move_history[-1]['promoted_to'] = piece_type
                    self.move_history[-1]['was_promotion'] = True
                
                self.pawn_promotion = None
                self.switch_player()
                self.update_game_state()
                break
    
    def update_game_state(self):
        """Check for check, checkmate, or stalemate"""
        other_player = 'black' if self.current_player == 'white' else 'white'
        
        if self.board.is_checkmate(other_player):
            self.game_over = True
            self.winner = self.current_player
            # Show checkmate dialog
            self.confirmation_dialog = {
                'title': 'CHECKMATE!',
                'message': f'{self.current_player.upper()} WINS!',
                'action': 'game_over',
                'is_game_over': True
            }
        elif self.board.is_stalemate(other_player):
            self.game_over = True
            self.winner = 'draw'
            # Show stalemate dialog
            self.confirmation_dialog = {
                'title': 'STALEMATE!',
                'message': 'The game is a DRAW!',
                'action': 'game_over',
                'is_game_over': True
            }
        
        # Update check status
        self.in_check = self.board.is_in_check(other_player)
    
    def show_restart_confirmation(self):
        """Show restart confirmation dialog"""
        self.confirmation_dialog = {
            'title': 'Restart Game?',
            'message': 'Are you sure you want to restart?',
            'action': 'restart'
        }
    
    def show_quit_confirmation(self):
        """Show quit confirmation dialog"""
        self.confirmation_dialog = {
            'title': 'Quit Game?',
            'message': 'Are you sure you want to quit?',
            'action': 'quit'
        }
    
    def _handle_confirmation(self, pos):
        """Handle confirmation dialog button clicks"""
        dialog = self.confirmation_dialog
        
        # Calculate dialog box position (must match draw_confirmation_dialog)
        dialog_width = 400
        dialog_height = 200
        dialog_x = (self.window_width - dialog_width) // 2
        dialog_y = (self.window_height - dialog_height) // 2
        
        # Button positions in dialog (must match draw_confirmation_dialog)
        yes_rect = pygame.Rect(dialog_x + 50, dialog_y + 140, 120, 40)
        no_rect = pygame.Rect(dialog_x + 230, dialog_y + 140, 120, 40)
        
        if yes_rect.collidepoint(pos):
            if dialog['action'] == 'restart':
                self.reset_game()
            elif dialog['action'] == 'quit':
                pygame.quit()
                exit()
            elif dialog['action'] == 'game_over':
                # For game over (checkmate/stalemate), yes button restarts
                self.reset_game()
            self.confirmation_dialog = None
        elif no_rect.collidepoint(pos):
            if dialog.get('action') == 'game_over':
                # For game over dialogs, no button means quit
                pygame.quit()
                exit()
            self.confirmation_dialog = None
    
    def switch_player(self):
        """Switch to the other player"""
        self.current_player = 'black' if self.current_player == 'white' else 'white'
    
    def reset_game(self):
        """Reset the game"""
        self.board.reset()
        self.selected_piece = None
        self.valid_moves = []
        self.current_player = 'white'
        self.game_over = False
        self.winner = None
        self.move_history = []
        self.redo_history = []
        self.in_check = False
        self.pawn_promotion = None
        
        # Reset CPU state if playing against CPU
        if self.game_mode == 'cpu':
            self.cpu_move_delay = 0
    
    def draw(self):
        """Draw the game board and pieces"""
        self.screen.fill(self.WHITE)
        self.draw_board()
        self.draw_pieces()
        self.draw_highlights()
        self.draw_panel()
        
        if self.pawn_promotion:
            self.draw_promotion_menu()
        
        if self.confirmation_dialog:
            self.draw_confirmation_dialog()
        
        pygame.display.flip()
    
    def draw_board(self):
        """Draw the chess board with squares"""
        for row in range(8):
            for col in range(8):
                # Flip board if needed
                display_row = 7 - row if self.board_flipped else row
                display_col = 7 - col if self.board_flipped else col
                
                rect = pygame.Rect(self.board_x + display_col * self.SQUARE_SIZE, display_row * self.SQUARE_SIZE, 
                                   self.SQUARE_SIZE, self.SQUARE_SIZE)
                
                # Alternate square colors
                color = self.LIGHT_SQUARE if (row + col) % 2 == 0 else self.DARK_SQUARE
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.DARK_GRAY, rect, 1)
    
    def draw_pieces(self):
        """Draw all pieces on the board using images"""
        for row in range(8):
            for col in range(8):
                piece = self.board.get_piece(row, col)
                if piece is not None:
                    # Flip coordinates if needed
                    display_row = 7 - row if self.board_flipped else row
                    display_col = 7 - col if self.board_flipped else col
                    
                    x = self.board_x + display_col * self.SQUARE_SIZE + self.SQUARE_SIZE // 2
                    y = display_row * self.SQUARE_SIZE + self.SQUARE_SIZE // 2
                    
                    # Get the image for this piece
                    img = self.piece_images[piece.color].get(piece.piece_type)
                    if img is not None:
                        img_rect = img.get_rect(center=(x, y))
                        self.screen.blit(img, img_rect)
    
    def draw_highlights(self):
        """Draw selection and valid move highlights"""
        # Highlight selected piece
        if self.selected_piece:
            row, col = self.selected_piece
            # Flip coordinates if needed
            display_row = 7 - row if self.board_flipped else row
            display_col = 7 - col if self.board_flipped else col
            
            rect = pygame.Rect(self.board_x + display_col * self.SQUARE_SIZE, display_row * self.SQUARE_SIZE,
                               self.SQUARE_SIZE, self.SQUARE_SIZE)
            pygame.draw.rect(self.screen, self.SELECTED_COLOR, rect, 3)
        
        # Highlight valid moves
        for row, col in self.valid_moves:
            # Flip coordinates if needed
            display_row = 7 - row if self.board_flipped else row
            display_col = 7 - col if self.board_flipped else col
            
            center_x = self.board_x + display_col * self.SQUARE_SIZE + self.SQUARE_SIZE // 2
            center_y = display_row * self.SQUARE_SIZE + self.SQUARE_SIZE // 2
            pygame.draw.circle(self.screen, self.HIGHLIGHT_COLOR, (center_x, center_y), 5)
    
    def draw_panel(self):
        """Draw the side panel with info and buttons"""
        # Draw panel background
        panel_rect = pygame.Rect(self.panel_x, 0, self.panel_width, self.window_height)
        pygame.draw.rect(self.screen, self.PANEL_COLOR, panel_rect)
        pygame.draw.rect(self.screen, self.DARK_GRAY, panel_rect, 2)
        
        # Draw current player info
        player_color = (200, 100, 100) if self.current_player == 'white' else (50, 50, 50)
        player_text = self.large_font.render("Current Player:", True, self.BLACK)
        self.screen.blit(player_text, (self.panel_x + 20, 320))
        
        player_name = self.large_font.render(self.current_player.upper(), True, player_color)
        self.screen.blit(player_name, (self.panel_x + 20, 355))
        
        # Draw check status - specify which king
        if self.in_check:
            other_player = 'black' if self.current_player == 'white' else 'white'
            check_text = self.font.render(f"{other_player.upper()} KING IN CHECK!", True, (255, 0, 0))
            self.screen.blit(check_text, (self.panel_x + 20, 390))
        
        # Draw game status
        if self.game_over:
            if self.winner == 'draw':
                status_text = self.font.render("Stalemate - DRAW", True, self.BLACK)
            else:
                status_text = self.font.render(f"{self.winner.upper()} WINS!", True, (0, 150, 0))
            self.screen.blit(status_text, (self.panel_x + 20, 410))
        
        # Draw buttons
        for button in self.buttons.values():
            button.draw(self.screen, self.font)
    
    def draw_promotion_menu(self):
        """Draw pawn promotion selection menu"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.window_width, self.window_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        title_text = self.large_font.render("Promote Pawn To:", True, self.WHITE)
        title_rect = title_text.get_rect(center=(self.window_width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Promotion options
        pieces = ['queen', 'rook', 'bishop', 'knight']
        promo_y = self.window_height // 2 - 100
        promo_width = 60
        promo_height = 60
        spacing = 80
        promo_x = self.window_width // 2 - 120
        
        for i, piece_type in enumerate(pieces):
            rect = pygame.Rect(promo_x + i * spacing, promo_y, promo_width, promo_height)
            pygame.draw.rect(self.screen, (100, 150, 255), rect)
            pygame.draw.rect(self.screen, self.WHITE, rect, 2)
            
            # Get piece image
            color = self.pawn_promotion[2]
            img = self.piece_images[color].get(piece_type)
            if img:
                img_small = pygame.transform.scale(img, (40, 40))
                img_rect = img_small.get_rect(center=rect.center)
                self.screen.blit(img_small, img_rect)
            
            # Piece name
            name_text = self.font.render(piece_type.upper()[:1], True, self.WHITE)
            name_rect = name_text.get_rect(center=(rect.centerx, rect.centery + 35))
            self.screen.blit(name_text, name_rect)
    
    def draw_confirmation_dialog(self):
        """Draw confirmation dialog"""
        dialog = self.confirmation_dialog
        
        # Semi-transparent overlay
        overlay = pygame.Surface((self.window_width, self.window_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Dialog box
        dialog_width = 400
        dialog_height = 200
        dialog_x = (self.window_width - dialog_width) // 2
        dialog_y = (self.window_height - dialog_height) // 2
        
        dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)
        pygame.draw.rect(self.screen, self.WHITE, dialog_rect)
        pygame.draw.rect(self.screen, self.BLACK, dialog_rect, 3)
        
        # Title
        title_text = self.large_font.render(dialog['title'], True, self.BLACK)
        self.screen.blit(title_text, (dialog_x + 20, dialog_y + 20))
        
        # Message
        message_text = self.font.render(dialog['message'], True, self.BLACK)
        self.screen.blit(message_text, (dialog_x + 20, dialog_y + 80))
        
        # Yes/No buttons
        yes_rect = pygame.Rect(dialog_x + 50, dialog_y + 140, 120, 40)
        no_rect = pygame.Rect(dialog_x + 230, dialog_y + 140, 120, 40)
        
        pygame.draw.rect(self.screen, (100, 200, 100), yes_rect)
        pygame.draw.rect(self.screen, self.BLACK, yes_rect, 2)
        
        # Determine button labels based on dialog type
        if dialog.get('action') == 'game_over':
            yes_label = "Restart"
            no_label = "Quit"
        else:
            yes_label = "Yes"
            no_label = "No"
        
        yes_text = self.font.render(yes_label, True, self.BLACK)
        yes_text_rect = yes_text.get_rect(center=yes_rect.center)
        self.screen.blit(yes_text, yes_text_rect)
        
        pygame.draw.rect(self.screen, (200, 100, 100), no_rect)
        pygame.draw.rect(self.screen, self.BLACK, no_rect, 2)
        no_text = self.font.render(no_label, True, self.BLACK)
        no_text_rect = no_text.get_rect(center=no_rect.center)
        self.screen.blit(no_text, no_text_rect)
