from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import chess
from model import ChessNet
from mcts import MCTS
import os

app = Flask(__name__)
CORS(app) # Enable CORS for all routes

# Load model
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = ChessNet().to(device)
if os.path.exists("model.pth"):
    print("Loading existing model...")
    try:
        model.load_state_dict(torch.load("model.pth", map_location=device))
    except Exception as e:
        print(f"Error loading model: {e}")
else:
    print("No model found, initializing random weights. AI will be weak until trained.")

model.eval()
mcts = MCTS(model, num_simulations=50, device=device) # Increase sims for better play if possible

@app.route('/reload', methods=['GET'])
def reload_model():
    if os.path.exists("model.pth"):
        try:
            model.load_state_dict(torch.load("model.pth", map_location=device))
            return jsonify({'message': 'Model reloaded successfully'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    return jsonify({'error': 'No model found'}), 404

@app.route('/move', methods=['POST'])
def get_move():
    data = request.json
    fen = data.get('fen')
    
    if not fen:
        return jsonify({'error': 'No FEN provided'}), 400
        
    board = chess.Board(fen)
    
    if board.is_game_over():
        return jsonify({'message': 'Game over'}), 200
        
    print(f"Analyzing position: {fen}")
    root = mcts.search(board)
    
    # Use temperature=0 for competitive play (best move)
    moves, probs = mcts.get_action_prob(root, temperature=0)
    
    if not moves:
        return jsonify({'error': 'No moves found'}), 500
        
    best_move = moves[0] # Since temp=0, this is the best move
    
    return jsonify({
        'move': best_move.uci(),
        'san': board.san(best_move)
    })

if __name__ == '__main__':
    print("Starting Chess AI Server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)
