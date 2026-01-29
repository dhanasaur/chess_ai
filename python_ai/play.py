import torch
import chess
from model import ChessNet
from mcts import MCTS

def play_game():
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = ChessNet().to(device)
    if not os.path.exists("model.pth"):
        print("No model found! Run train.py first.")
        # But we can still play with random weights
    else:
        model.load_state_dict(torch.load("model.pth", map_location=device))
        
    mcts = MCTS(model, num_simulations=50, device=device)
    board = chess.Board()
    
    while not board.is_game_over():
        print("\n" + str(board))
        if board.turn == chess.WHITE:
            # Human move (or AI if we want AI vs AI)
            move_str = input("Enter your move (e.g. e2e4): ")
            try:
                move = chess.Move.from_uci(move_str)
                if move in board.legal_moves:
                    board.push(move)
                else:
                    print("Illegal move.")
            except:
                print("Invalid format.")
        else:
            print("AI thinking...")
            root = mcts.search(board)
            move, _ = mcts.get_action_prob(root, temperature=0) # Best move
            # move is a list, get first (best)
            best_move = move[0]
            print(f"AI plays: {best_move}")
            board.push(best_move)
            
    print("Game Over")
    print(board.result())

import os
if __name__ == "__main__":
    play_game()
