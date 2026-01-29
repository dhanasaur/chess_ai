import chess
import numpy as np
import torch

def board_to_tensor(board):
    """
    Converts a chess.Board object to a 12x8x8 tensor.
    Channels:
    0-5: White pieces (P, N, B, R, Q, K)
    6-11: Black pieces (P, N, B, R, Q, K)
    """
    # 12 channels for pieces.
    # We could add more for repetitions, color to move, castling rights, en passant.
    # For this simplified version, we stick to 12.
    
    tensor = np.zeros((12, 8, 8), dtype=np.float32)
    
    piece_map = {
        chess.PAWN: 0,
        chess.KNIGHT: 1,
        chess.BISHOP: 2,
        chess.ROOK: 3,
        chess.QUEEN: 4,
        chess.KING: 5
    }
    
    for square, piece in board.piece_map().items():
        rank, file = chess.square_rank(square), chess.square_file(square)
        channel = piece_map[piece.piece_type]
        if piece.color == chess.BLACK:
            channel += 6
        tensor[channel, rank, file] = 1.0
            
    return torch.from_numpy(tensor).unsqueeze(0) # Add batch dimension related to standard model input

def move_to_index(move):
    """
    Simplistic mapping of moves to indices [0, 4095].
    Source square (0-63) * 64 + Target square (0-63).
    """
    return move.from_square * 64 + move.to_square

def index_to_move(index, board):
    """
    Converts an index back to a chess.Move object.
    Checks legality against board for simple validation handled by MCTS, 
    but strictly translates here.
    """
    from_square = index // 64
    to_square = index % 64
    
    # Handle promotion: naive mapping assumes Queen promotion for simplicity in this encoding
    # A full AlphaZero encoding is much more complex (plane based).
    # We will try to create a move and if it needs promotion, we default to Queen.
    move = chess.Move(from_square, to_square)
    
    if chess.square_rank(to_square) in (0, 7) and board.piece_type_at(from_square) == chess.PAWN:
         move.promotion = chess.QUEEN
         
    return move
