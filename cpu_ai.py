"""
CPU AI for chess game - Handles computer player moves with strategic evaluation
"""

from board import Board, Piece

class ChessAI:
    """Advanced chess AI with multi-level strategic evaluation and minimax"""
    
    # Piece values for evaluation
    PIECE_VALUES = {
        'pawn': 1,
        'knight': 3,
        'bishop': 3,
        'rook': 5,
        'queen': 9,
        'king': 0
    }
    
    # Piece-square tables for better positioning
    CENTER_SQUARES = [(3, 3), (3, 4), (4, 3), (4, 4)]
    EXTENDED_CENTER = [(2, 2), (2, 3), (2, 4), (2, 5),
                       (3, 2), (3, 3), (3, 4), (3, 5),
                       (4, 2), (4, 3), (4, 4), (4, 5),
                       (5, 2), (5, 3), (5, 4), (5, 5)]
    
    # Square bonuses for different pieces
    KNIGHT_OUTPOSTS = [(3, 3), (3, 4), (4, 3), (4, 4), (2, 3), (2, 4), (5, 3), (5, 4)]
    ROOK_SEVENTH_RANK = {  # Rooks on 7th rank are powerful
        'white': 6,  # white's 7th rank is row 1
        'black': 1   # black's 7th rank is row 6
    }
    
    def __init__(self, color):
        """Initialize AI for given color (white or black)"""
        self.color = color
        self.opponent_color = 'black' if color == 'white' else 'white'
    
    def get_best_move(self, board):
        """
        Get the best move for the AI using 2-ply minimax with strategic evaluation
        Returns: (from_pos, to_pos) tuple or None if no moves available
        """
        all_moves = self._get_all_valid_moves(board)
        
        if not all_moves:
            return None
        
        # If only one move, take it
        if len(all_moves) == 1:
            return all_moves[0]
        
        # Use 2-ply minimax for stronger evaluation
        best_move = None
        best_score = float('-inf')
        
        for move in all_moves:
            from_pos, to_pos = move
            # Evaluate with 2-ply minimax
            score = self._minimax_score(board, from_pos, to_pos, depth=1)
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def _minimax_score(self, board, from_pos, to_pos, depth=0):
        """
        Minimax evaluation with depth control
        depth=1 means evaluate opponent's best response
        """
        # Simulate this move
        temp_board = self._simulate_move(board, from_pos, to_pos)
        
        # Get AI's immediate score for this move
        my_score = self._evaluate_position(temp_board, self.color)
        
        if depth == 0:
            return my_score
        
        # Look at opponent's best response
        opponent_moves = self._get_all_valid_moves_on_board(temp_board, self.opponent_color)
        
        if not opponent_moves:
            # Opponent has no moves - check for checkmate/stalemate
            if temp_board.is_in_check(self.opponent_color):
                return 1000  # Checkmate - huge bonus
            else:
                return my_score  # Stalemate
        
        # Find opponent's best move
        opponent_best_score = float('-inf')
        for opp_move in opponent_moves[:10]:  # Limit to top 10 moves for efficiency
            opp_from, opp_to = opp_move
            opp_temp = self._simulate_move(temp_board, opp_from, opp_to)
            opp_score = self._evaluate_position(opp_temp, self.color)
            opponent_best_score = max(opponent_best_score, opp_score)
        
        # Average: my score minus opponent's best counter-response
        return my_score - (opponent_best_score * 0.4)
    
    def _get_all_valid_moves(self, board):
        """Get all valid moves for the AI's color"""
        return self._get_all_valid_moves_on_board(board, self.color)
    
    def _get_all_valid_moves_on_board(self, board, color):
        """Get all valid moves for a specific color"""
        moves = []
        
        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                
                if piece and piece.color == color:
                    valid_destinations = board.get_valid_moves(row, col)
                    for dest_row, dest_col in valid_destinations:
                        moves.append(((row, col), (dest_row, dest_col)))
        
        return moves
    
    def _evaluate_position(self, board, evaluating_for_color):
        """
        Comprehensive board position evaluation from the perspective of evaluating_for_color
        Considers: material, piece activity, pawn structure, king safety, control of board
        """
        score = 0.0
        opponent_color = 'black' if evaluating_for_color == 'white' else 'white'
        
        # ============ 1. MATERIAL BALANCE ============
        my_material = 0
        opp_material = 0
        
        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if piece:
                    value = self.PIECE_VALUES.get(piece.piece_type, 0)
                    if piece.color == evaluating_for_color:
                        my_material += value
                    else:
                        opp_material += value
        
        score += (my_material - opp_material) * 10
        
        # ============ 2. PIECE ACTIVITY & POSITIONING ============
        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if not piece:
                    continue
                
                if piece.color == evaluating_for_color:
                    # Friendly piece
                    valid_moves = board.get_valid_moves(row, col)
                    mobility = len(valid_moves)
                    
                    # More mobility is better
                    score += mobility * 0.3
                    
                    # Center control bonus
                    if (row, col) in self.CENTER_SQUARES:
                        score += 5
                    elif (row, col) in self.EXTENDED_CENTER:
                        score += 2
                    
                    # Piece-specific bonuses
                    if piece.piece_type == 'knight':
                        if (row, col) in self.KNIGHT_OUTPOSTS:
                            score += 4  # Knight outposts
                    
                    elif piece.piece_type == 'rook':
                        if self._is_rook_on_open_file(board, row, col):
                            score += 5  # Rook on open file
                        if (row == self.ROOK_SEVENTH_RANK[evaluating_for_color] and 
                            evaluating_for_color == 'white' or 
                            row == 1):
                            score += 3  # Rook on 7th rank
                    
                    elif piece.piece_type == 'bishop':
                        if self._is_bishop_active(board, row, col):
                            score += 2  # Bishop pair bonus
                    
                    elif piece.piece_type == 'pawn':
                        score += self._evaluate_pawn_position(board, row, col, evaluating_for_color)
                    
                    elif piece.piece_type == 'king':
                        if self._is_king_safe(board, evaluating_for_color):
                            score += 0  # Safety already evaluated
        
        # ============ 3. PAWN STRUCTURE ANALYSIS ============
        score += self._evaluate_pawn_structure(board, evaluating_for_color)
        
        # ============ 4. KING SAFETY ============
        if self._is_king_under_heavy_attack(board, evaluating_for_color):
            score -= 15  # King under attack penalty
        elif not self._is_king_safe(board, evaluating_for_color):
            score -= 5
        
        # ============ 5. CHECK STATE ============
        if board.is_in_check(evaluating_for_color):
            score -= 3  # In check is slightly negative
        else:
            if board.is_in_check(opponent_color):
                score += 6  # Opponent in check is good
        
        # ============ 6. PASSED PAWNS ============
        score += self._evaluate_passed_pawns(board, evaluating_for_color) * 8
        
        return score
    
    def _evaluate_move(self, board, from_pos, to_pos):
        """
        Quick evaluation of a single move
        Used for move sorting/filtering
        """
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        piece = board.board[from_row][from_col]
        target = board.board[to_row][to_col]
        
        score = 0.0
        
        # ============ CAPTURES - HIGHEST PRIORITY ============
        if target and target.color == self.opponent_color:
            captured_value = self.PIECE_VALUES.get(target.piece_type, 0) * 10
            score += captured_value
            
            if target.piece_type == 'queen':
                score += 50
            elif target.piece_type == 'rook':
                score += 25
        
        # ============ PROMOTIONS ============
        if piece.piece_type == 'pawn':
            if (self.color == 'white' and to_row == 0) or (self.color == 'black' and to_row == 7):
                score += 80
        
        # ============ CHECKS ============
        temp_board = self._simulate_move(board, from_pos, to_pos)
        if temp_board.is_in_check(self.opponent_color):
            if temp_board.is_checkmate(self.opponent_color):
                score += 1000
            else:
                score += 8
        
        # ============ SAFETY ============
        if self._would_be_captured(board, to_row, to_col, piece.piece_type):
            piece_value = self.PIECE_VALUES.get(piece.piece_type, 0) * 10
            score -= piece_value
        
        return score
    
    def _is_rook_on_open_file(self, board, row, col):
        """Check if rook is on an open file (no pawns blocking)"""
        for r in range(8):
            if r != row:
                piece = board.board[r][col]
                if piece and piece.piece_type == 'pawn':
                    return False
        return True
    
    def _is_bishop_active(self, board, row, col):
        """Check if bishop has good diagonal mobility"""
        bishop = board.board[row][col]
        if not bishop or bishop.piece_type != 'bishop':
            return False
        
        # Count pieces on diagonals
        diagonal_pieces = 0
        
        # Check all diagonals from bishop position
        for r in range(8):
            for c in range(8):
                if abs(r - row) == abs(c - col) and (r, c) != (row, col):
                    piece = board.board[r][c]
                    if piece and piece.color == bishop.color and piece.piece_type != 'pawn':
                        diagonal_pieces += 1
        
        return diagonal_pieces < 3  # Active if not too many pieces blocking
    
    def _evaluate_pawn_position(self, board, row, col, color):
        """Evaluate a pawn's position and advancement"""
        score = 0.0
        
        # Advance towards promotion
        if color == 'white':
            advancement = (7 - row) * 0.5  # Closer to rank 0
        else:
            advancement = row * 0.5  # Closer to rank 7
        
        score += advancement
        
        # Passed pawn bonus
        if self._is_passed_pawn(board, row, col, color):
            score += 3
        
        # Double/triple pawn penalty
        if self._is_doubled_pawn(board, row, col, color):
            score -= 1
        
        # Protected pawn bonus
        if self._is_pawn_protected(board, row, col, color):
            score += 0.5
        
        return score
    
    def _evaluate_pawn_structure(self, board, color):
        """Evaluate overall pawn structure"""
        score = 0.0
        opponent_color = 'black' if color == 'white' else 'white'
        
        # Penalize isolated pawns
        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if piece and piece.piece_type == 'pawn':
                    if piece.color == color:
                        if self._is_isolated_pawn(board, row, col, color):
                            score -= 0.5
        
        return score
    
    def _is_passed_pawn(self, board, row, col, color):
        """Check if pawn is passed (no opponent pawns in front)"""
        piece = board.board[row][col]
        if not piece or piece.piece_type != 'pawn' or piece.color != color:
            return False
        
        opponent_color = 'black' if color == 'white' else 'white'
        
        if color == 'white':
            # Check if any opponent pawns ahead on same or adjacent files
            for r in range(row - 1, -1, -1):
                for c in [col - 1, col, col + 1]:
                    if 0 <= c < 8:
                        opp = board.board[r][c]
                        if opp and opp.piece_type == 'pawn' and opp.color == opponent_color:
                            return False
        else:
            # Check if any opponent pawns ahead
            for r in range(row + 1, 8):
                for c in [col - 1, col, col + 1]:
                    if 0 <= c < 8:
                        opp = board.board[r][c]
                        if opp and opp.piece_type == 'pawn' and opp.color == opponent_color:
                            return False
        
        return True
    
    def _is_doubled_pawn(self, board, row, col, color):
        """Check if there are multiple pawns on same file"""
        count = 0
        for r in range(8):
            piece = board.board[r][col]
            if piece and piece.piece_type == 'pawn' and piece.color == color:
                count += 1
        return count > 1
    
    def _is_isolated_pawn(self, board, row, col, color):
        """Check if pawn has no friendly pawns on adjacent files"""
        for c in [col - 1, col + 1]:
            if 0 <= c < 8:
                for r in range(8):
                    piece = board.board[r][c]
                    if piece and piece.piece_type == 'pawn' and piece.color == color:
                        return False
        return True
    
    def _is_pawn_protected(self, board, row, col, color):
        """Check if pawn is protected by another pawn"""
        if color == 'white':
            protect_rows = [row + 1]
        else:
            protect_rows = [row - 1]
        
        for protect_row in protect_rows:
            for protect_col in [col - 1, col + 1]:
                if 0 <= protect_row < 8 and 0 <= protect_col < 8:
                    piece = board.board[protect_row][protect_col]
                    if piece and piece.piece_type == 'pawn' and piece.color == color:
                        return True
        return False
    
    def _evaluate_passed_pawns(self, board, color):
        """Count and value passed pawns"""
        passed_count = 0
        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if piece and piece.piece_type == 'pawn' and piece.color == color:
                    if self._is_passed_pawn(board, row, col, color):
                        passed_count += 1
        return passed_count
    
    def _is_king_safe(self, board, color):
        """Basic king safety check"""
        king_pos = self._find_king(board, color)
        if not king_pos:
            return True
        
        king_row, king_col = king_pos
        
        # Check if king has escape squares
        escape_count = 0
        for r in range(max(0, king_row - 1), min(8, king_row + 2)):
            for c in range(max(0, king_col - 1), min(8, king_col + 2)):
                if (r, c) != (king_row, king_col):
                    if not self._would_be_captured(board, r, c, 'king'):
                        escape_count += 1
        
        return escape_count > 0
    
    def _is_king_under_heavy_attack(self, board, color):
        """Check if king is under multiple threats"""
        king_pos = self._find_king(board, color)
        if not king_pos:
            return False
        
        opponent_color = 'black' if color == 'white' else 'white'
        threat_count = 0
        king_row, king_col = king_pos
        
        for r in range(8):
            for c in range(8):
                piece = board.board[r][c]
                if piece and piece.color == opponent_color:
                    valid_moves = board.get_valid_moves(r, c)
                    if (king_row, king_col) in valid_moves:
                        threat_count += 1
        
        return threat_count > 2
    
    def _is_piece_protected(self, board, row, col):
        """Check if a piece has a defender"""
        piece = board.board[row][col]
        if not piece:
            return False
        
        # Check if any friendly piece can defend this square
        for r in range(8):
            for c in range(8):
                defender = board.board[r][c]
                if defender and defender.color == piece.color and (r, c) != (row, col):
                    valid_moves = board.get_valid_moves(r, c)
                    if (row, col) in valid_moves:
                        return True
        return False
    
    def _would_be_captured(self, board, row, col, piece_type):
        """Check if a piece at this position would be captured by opponent"""
        for r in range(8):
            for c in range(8):
                opponent_piece = board.board[r][c]
                if opponent_piece and opponent_piece.color == self.opponent_color:
                    valid_moves = board.get_valid_moves(r, c)
                    if (row, col) in valid_moves:
                        return True
        return False
    
    def _find_king(self, board, color):
        """Find king position for given color"""
        for r in range(8):
            for c in range(8):
                piece = board.board[r][c]
                if piece and piece.color == color and piece.piece_type == 'king':
                    return (r, c)
        return None
    
    def _simulate_move(self, board, from_pos, to_pos):
        """
        Simulate a move on a temporary board
        Returns: new Board object with move applied
        """
        # Create a copy of the board state
        temp_board = Board()
        
        # Copy all pieces
        for r in range(8):
            for c in range(8):
                original = board.board[r][c]
                if original:
                    temp_piece = Piece(original.color, original.piece_type, temp_board)
                    temp_board.board[r][c] = temp_piece
                else:
                    temp_board.board[r][c] = None
        
        # Copy game state
        temp_board.castling_rights = {color: side.copy() 
                                      for color, side in board.castling_rights.items()}
        temp_board.en_passant_target = board.en_passant_target
        
        # Apply the move
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        temp_board.move_piece(from_row, from_col, to_row, to_col)
        
        return temp_board
