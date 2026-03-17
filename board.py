"""
Board representation and piece management
"""

class Piece:
    """Base class for chess pieces"""
    
    def __init__(self, color, piece_type, board_ref=None):
        self.color = color  # 'white' or 'black'
        self.piece_type = piece_type  # 'pawn', 'knight', 'bishop', 'rook', 'queen', 'king'
        self.unicode_symbol = self._get_symbol()
        self._board_ref = board_ref  # Reference to board for special moves
    
    def _get_symbol(self):
        symbols = {
            ('white', 'pawn'): '♙',
            ('white', 'knight'): '♘',
            ('white', 'bishop'): '♗',
            ('white', 'rook'): '♖',
            ('white', 'queen'): '♕',
            ('white', 'king'): '♔',
            ('black', 'pawn'): '♟',
            ('black', 'knight'): '♞',
            ('black', 'bishop'): '♝',
            ('black', 'rook'): '♜',
            ('black', 'queen'): '♛',
            ('black', 'king'): '♚',
        }
        return symbols.get((self.color, self.piece_type), '?')
    
    def get_possible_moves(self, row, col, board):
        """Return list of possible moves from current position"""
        if self.piece_type == 'pawn':
            return self._pawn_moves(row, col, board)
        elif self.piece_type == 'knight':
            return self._knight_moves(row, col, board)
        elif self.piece_type == 'bishop':
            return self._bishop_moves(row, col, board)
        elif self.piece_type == 'rook':
            return self._rook_moves(row, col, board)
        elif self.piece_type == 'queen':
            return self._queen_moves(row, col, board)
        elif self.piece_type == 'king':
            return self._king_moves(row, col, board)
        return []
    
    def _pawn_moves(self, row, col, board):
        moves = []
        direction = -1 if self.color == 'white' else 1
        start_row = 6 if self.color == 'white' else 1
        
        # One square forward
        new_row = row + direction
        if 0 <= new_row < 8 and board[new_row][col] is None:
            moves.append((new_row, col))
            
            # Two squares from start
            if row == start_row:
                new_row = row + 2 * direction
                if board[new_row][col] is None:
                    moves.append((new_row, col))
        
        # Diagonal captures
        for new_col in [col - 1, col + 1]:
            new_row = row + direction
            if 0 <= new_row < 8 and 0 <= new_col < 8:
                if board[new_row][new_col] is not None and board[new_row][new_col].color != self.color:
                    moves.append((new_row, new_col))
        
        # En passant
        if hasattr(self, '_board_ref'):
            board_obj = self._board_ref
            if board_obj.en_passant_target is not None:
                target_row, target_col = board_obj.en_passant_target
                # Can capture en passant if pawn is on the right rank
                capture_rank = 3 if self.color == 'white' else 4
                if row == capture_rank:
                    for new_col in [col - 1, col + 1]:
                        if new_col == target_col and target_row == row + direction:
                            moves.append((target_row, target_col))
        
        return moves
    
    def _knight_moves(self, row, col, board):
        moves = []
        knight_moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
        
        for dr, dc in knight_moves:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target = board[new_row][new_col]
                if target is None or target.color != self.color:
                    moves.append((new_row, new_col))
        
        return moves
    
    def _bishop_moves(self, row, col, board):
        return self._diagonal_moves(row, col, board)
    
    def _rook_moves(self, row, col, board):
        return self._straight_moves(row, col, board)
    
    def _queen_moves(self, row, col, board):
        return self._diagonal_moves(row, col, board) + self._straight_moves(row, col, board)
    
    def _king_moves(self, row, col, board):
        moves = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board[new_row][new_col]
                    if target is None or target.color != self.color:
                        moves.append((new_row, new_col))
        
        return moves
    
    def _diagonal_moves(self, row, col, board):
        moves = []
        for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            for i in range(1, 8):
                new_row, new_col = row + dr * i, col + dc * i
                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break
                target = board[new_row][new_col]
                if target is None:
                    moves.append((new_row, new_col))
                elif target.color != self.color:
                    moves.append((new_row, new_col))
                    break
                else:
                    break
        return moves
    
    def _straight_moves(self, row, col, board):
        moves = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            for i in range(1, 8):
                new_row, new_col = row + dr * i, col + dc * i
                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break
                target = board[new_row][new_col]
                if target is None:
                    moves.append((new_row, new_col))
                elif target.color != self.color:
                    moves.append((new_row, new_col))
                    break
                else:
                    break
        return moves


class Board:
    """Chess board representation"""
    
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self._setup_pieces()
        self.en_passant_target = None  # Target square for en passant
        self.castling_rights = {  # Track castling eligibility
            'white': {'king_side': True, 'queen_side': True},
            'black': {'king_side': True, 'queen_side': True}
        }
        self.move_count = 0  # For detecting threefold repetition
    
    def _setup_pieces(self):
        """Initialize pieces to starting positions"""
        # White pieces
        self.board[7][0] = Piece('white', 'rook', self)
        self.board[7][1] = Piece('white', 'knight', self)
        self.board[7][2] = Piece('white', 'bishop', self)
        self.board[7][3] = Piece('white', 'queen', self)
        self.board[7][4] = Piece('white', 'king', self)
        self.board[7][5] = Piece('white', 'bishop', self)
        self.board[7][6] = Piece('white', 'knight', self)
        self.board[7][7] = Piece('white', 'rook', self)
        
        for col in range(8):
            self.board[6][col] = Piece('white', 'pawn', self)
        
        # Black pieces
        self.board[0][0] = Piece('black', 'rook', self)
        self.board[0][1] = Piece('black', 'knight', self)
        self.board[0][2] = Piece('black', 'bishop', self)
        self.board[0][3] = Piece('black', 'queen', self)
        self.board[0][4] = Piece('black', 'king', self)
        self.board[0][5] = Piece('black', 'bishop', self)
        self.board[0][6] = Piece('black', 'knight', self)
        self.board[0][7] = Piece('black', 'rook', self)
        
        for col in range(8):
            self.board[1][col] = Piece('black', 'pawn', self)
    
    def get_piece(self, row, col):
        """Get piece at position"""
        return self.board[row][col]
    
    def move_piece(self, from_row, from_col, to_row, to_col):
        """Move piece from one position to another"""
        piece = self.board[from_row][from_col]
        if piece is None:
            return None
        
        # Check if move is valid
        valid_moves = self.get_valid_moves(from_row, from_col)
        if (to_row, to_col) not in valid_moves:
            return None
        
        # Reset en passant target
        self.en_passant_target = None
        
        # Handle en passant capture
        if piece.piece_type == 'pawn':
            direction = -1 if piece.color == 'white' else 1
            # Check if this is an en passant capture
            if to_col != from_col and self.board[to_row][to_col] is None:
                # En passant - remove the captured pawn
                self.board[from_row][to_col] = None
            
            # Check for 2-square pawn move to set en passant target
            if abs(to_row - from_row) == 2:
                self.en_passant_target = (from_row + direction, from_col)
            
            # Handle pawn promotion
            if (piece.color == 'white' and to_row == 0) or (piece.color == 'black' and to_row == 7):
                # Return special value to indicate promotion needed
                self.board[to_row][to_col] = piece
                self.board[from_row][from_col] = None
                self.move_count += 1
                return 'promotion'
        
        # Handle castling
        if piece.piece_type == 'king':
            # Disable castling rights for this player
            self.castling_rights[piece.color]['king_side'] = False
            self.castling_rights[piece.color]['queen_side'] = False
            
            # Check for castling move
            if abs(to_col - from_col) == 2:
                # King-side castling
                if to_col == 6:
                    rook = self.board[from_row][7]
                    self.board[from_row][5] = rook
                    self.board[from_row][7] = None
                # Queen-side castling
                elif to_col == 2:
                    rook = self.board[from_row][0]
                    self.board[from_row][3] = rook
                    self.board[from_row][0] = None
        
        # Disable castling if rook moves
        if piece.piece_type == 'rook':
            if from_col == 0:
                self.castling_rights[piece.color]['queen_side'] = False
            elif from_col == 7:
                self.castling_rights[piece.color]['king_side'] = False
        
        # Make the move
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        self.move_count += 1
        
        return True
    
    def promote_pawn(self, row, col, new_piece_type):
        """Promote a pawn to a new piece type"""
        piece = self.board[row][col]
        if piece is None or piece.piece_type != 'pawn':
            return False
        
        new_piece = Piece(piece.color, new_piece_type, self)
        self.board[row][col] = new_piece
        return True
    
    def reset(self):
        """Reset board to initial state"""
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self._setup_pieces()
        self.en_passant_target = None
        self.castling_rights = {
            'white': {'king_side': True, 'queen_side': True},
            'black': {'king_side': True, 'queen_side': True}
        }
        self.move_count = 0
    
    def find_king(self, color):
        """Find the position of the king"""
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece is not None and piece.color == color and piece.piece_type == 'king':
                    return (row, col)
        return None
    
    def is_square_attacked(self, row, col, by_color):
        """Check if a square is attacked by a given color"""
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece is not None and piece.color == by_color:
                    moves = piece.get_possible_moves(r, c, self.board)
                    if (row, col) in moves:
                        return True
        return False
    
    def is_in_check(self, color):
        """Check if king is in check"""
        king_pos = self.find_king(color)
        if king_pos is None:
            return False
        
        enemy_color = 'black' if color == 'white' else 'white'
        return self.is_square_attacked(king_pos[0], king_pos[1], enemy_color)
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, color):
        """Check if move is valid and doesn't leave king in check"""
        piece = self.board[from_row][from_col]
        if piece is None or piece.color != color:
            return False
        
        moves = piece.get_possible_moves(from_row, from_col, self.board)
        if (to_row, to_col) not in moves:
            return False
        
        # Simulate move and check if king is in check
        captured = self.board[to_row][to_col]
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        
        in_check = self.is_in_check(color)
        
        # Undo simulation
        self.board[from_row][from_col] = piece
        self.board[to_row][to_col] = captured
        
        return not in_check
    
    def get_valid_moves(self, row, col):
        """Get all valid moves for a piece that don't leave king in check"""
        piece = self.board[row][col]
        if piece is None:
            return []
        
        all_moves = piece.get_possible_moves(row, col, self.board)
        valid_moves = []
        
        for move in all_moves:
            if self.is_valid_move(row, col, move[0], move[1], piece.color):
                valid_moves.append(move)
        
        # Add castling moves for king
        if piece.piece_type == 'king' and not self.is_in_check(piece.color):
            # King-side castling
            if self.castling_rights[piece.color]['king_side']:
                rook = self.board[row][7]
                if rook is not None and rook.piece_type == 'rook' and rook.color == piece.color:
                    if self.board[row][5] is None and self.board[row][6] is None:
                        # Check if squares are not attacked
                        enemy_color = 'black' if piece.color == 'white' else 'white'
                        if not self.is_square_attacked(row, 5, enemy_color):
                            if not self.is_square_attacked(row, 6, enemy_color):
                                valid_moves.append((row, 6))
            
            # Queen-side castling
            if self.castling_rights[piece.color]['queen_side']:
                rook = self.board[row][0]
                if rook is not None and rook.piece_type == 'rook' and rook.color == piece.color:
                    if self.board[row][1] is None and self.board[row][2] is None and self.board[row][3] is None:
                        # Check if squares are not attacked
                        enemy_color = 'black' if piece.color == 'white' else 'white'
                        if not self.is_square_attacked(row, 2, enemy_color):
                            if not self.is_square_attacked(row, 3, enemy_color):
                                valid_moves.append((row, 2))
        
        return valid_moves
    
    def is_checkmate(self, color):
        """Check if the player is in checkmate"""
        if not self.is_in_check(color):
            return False
        
        # Check if there are any valid moves
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece is not None and piece.color == color:
                    if len(self.get_valid_moves(row, col)) > 0:
                        return False
        
        return True
    
    def is_stalemate(self, color):
        """Check if the player is in stalemate"""
        if self.is_in_check(color):
            return False
        
        # Check if there are any valid moves
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece is not None and piece.color == color:
                    if len(self.get_valid_moves(row, col)) > 0:
                        return False
        
        return True
