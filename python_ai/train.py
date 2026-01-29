import os
import torch
import torch.optim as optim
import chess
import numpy as np
import random
import time
from collections import deque
from model import ChessNet
from mcts import MCTS
from chess_utils import board_to_tensor, move_to_index

# Hyperparameters
MAX_BUFFER_SIZE = 10000 
MIN_BUFFER_SIZE = 500 # Wait for more data
BATCH_SIZE = 64 # Larger batch
EPOCHS_PER_ITERATION = 5
GAMES_PER_ITERATION = 20 # User requested 20+
MCTS_SIMS = 50 # Increased from 25
CPUCT = 1.0

# Constraints
MAX_MOVES = 400
RESIGN_THRESHOLD = -0.95
RESIGN_CONSECUTIVE = 3 # Moves in a row with low value to resign
DRAW_PENALTY = -0.1 # Slight penalty for drawing to encourage winning

class ReplayBuffer:
    def __init__(self, capacity):
        self.buffer = deque(maxlen=capacity)
        
    def push(self, experience):
        # experience: (board, policy, value)
        self.buffer.append(experience)
        
    def sample(self, batch_size):
        return random.sample(self.buffer, batch_size)
    
    def __len__(self):
        return len(self.buffer)

def self_play(model, mcts, num_games=1):
    new_examples = []
    
    for i in range(num_games):
        print(f"  > Self-play game {i+1}/{num_games}")
        board = chess.Board()
        move_count = 0 # Fix 1: Correct move counter
        low_verdict_count = 0
        resigned = False
        winner = None 
        
        while not board.is_game_over():
            # Fix 2: Hard cap logic
            if move_count >= MAX_MOVES:
                 print(f"    Max moves ({MAX_MOVES}) reached. Forced draw.")
                 winner = None # Draw
                 break
                 
            # Fix 3: Fix repetition detection
            if board.can_claim_threefold_repetition():
                print("    Threefold repetition. Scored as Draw.")
                winner = None # Draw
                break
                
            # Fix 4: Do NOT allow early draw claims (Removed old block)
            
            # 50-move rule provided by is_game_over() implicitly via is_fifty_moves(), 
            # but usually check explicitly if we want to break loop manually, 
            # but is_game_over() handles it. 
            # board.result() would be '1/2-1/2' if 50 moves.
            
            # --- MCTS Step ---
            root = mcts.search(board, add_noise=True, dirichlet_alpha=0.3, dirichlet_eps=0.25)
            
            # Resignation Check (Optional but kept as requested previously)
            root_value = root.value_avg
            if root_value < RESIGN_THRESHOLD:
                low_verdict_count += 1
            else:
                low_verdict_count = 0
                
            if low_verdict_count >= RESIGN_CONSECUTIVE:
                print(f"    Resigned at step {move_count} (Value {root_value:.2f})")
                resigned = True
                winner = not board.turn 
                break
            
            temp = 1.0 if move_count < 30 else 0.1
            
            moves, probs = mcts.get_action_prob(root, temperature=temp)
            
            policy_target = np.zeros(4096, dtype=np.float32)
            for move, prob in zip(moves, probs):
                idx = move_to_index(move)
                if idx < 4096:
                    policy_target[idx] = prob
            
            new_examples.append([board.copy(), policy_target, None])
            
            # Pick move
            move = np.random.choice(moves, p=probs)
            board.push(move)
            
            move_count += 1 # Fix 1: Only increment here
            
        # Determine result if not already determined by break
        if winner is None and not resigned and move_count < MAX_MOVES and not board.can_claim_threefold_repetition():
             # Game ended naturally (checkmate or stale/draw)
             if board.is_checkmate():
                 # If checkmate, the side whose turn it IS lost.
                 # The side who moved previous turn WON.
                 # python-chess outcome.winner gives the winner Color.
                 winner = board.outcome().winner
             else:
                 winner = None # Draw

        print(f"    Game finished in {move_count} moves. Winner: {winner}")
        
        # Assign values
        if winner is None:
            result_val = DRAW_PENALTY 
        elif winner == chess.WHITE:
            result_val = 1
        else:
            result_val = -1
            
        # Backfill
        for example in new_examples:
             if example[2] is None:
                 turn = example[0].turn
                 if turn == chess.WHITE:
                     example[2] = result_val
                 else:
                     if result_val == 1: example[2] = -1
                     elif result_val == -1: example[2] = 1
                     else: example[2] = DRAW_PENALTY
                     
    return new_examples

def train(model, replay_buffer, epochs=1, batch_size=32):
    if len(replay_buffer) < MIN_BUFFER_SIZE:
        print(f"Buffer size {len(replay_buffer)} < {MIN_BUFFER_SIZE}. Waiting...")
        return

    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)
    model.train()
    
    total_policy_loss = 0
    total_value_loss = 0
    batches = 0
    
    for epoch in range(epochs):
        # Sample a batch from replay buffer
        batch = replay_buffer.sample(batch_size)
        
        boards, policies, values = zip(*batch)
        
        input_tensor = torch.cat([board_to_tensor(b) for b in boards]).to(next(model.parameters()).device)
        target_policy = torch.tensor(np.array(policies), dtype=torch.float32).to(input_tensor.device)
        target_value = torch.tensor(np.array(values), dtype=torch.float32).unsqueeze(1).to(input_tensor.device)
        
        pred_policy, pred_value = model(input_tensor)
        
        # Loss
        policy_loss = -torch.mean(torch.sum(target_policy * pred_policy, dim=1))
        value_loss = torch.mean((target_value - pred_value) ** 2)
        
        loss = policy_loss + value_loss
        
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        total_policy_loss += policy_loss.item()
        total_value_loss += value_loss.item()
        batches += 1
            
    print(f"    Training Loss - Policy: {total_policy_loss/batches:.4f}, Value: {total_value_loss/batches:.4f}")

if __name__ == "__main__":
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}")
    
    model = ChessNet().to(device)
    mcts = MCTS(model, num_simulations=MCTS_SIMS, device=device)
    
    # Try to load existing
    if os.path.exists("model.pth"):
        print("Loading existing model...")
        model.load_state_dict(torch.load("model.pth"))
        
    replay_buffer = ReplayBuffer(MAX_BUFFER_SIZE)
    
    iteration = 0
    try:
        while True:
            iteration += 1
            print(f"\n--- Iteration {iteration} (20 Games) ---")
            
            # 1. Self Play
            new_data = self_play(model, mcts, num_games=GAMES_PER_ITERATION)
            
            # Add to buffer
            for ex in new_data:
                if ex[2] is not None:
                    replay_buffer.push(ex)
            
            print(f"  Buffer size: {len(replay_buffer)}")
            
            # 2. Train
            print("  Training...")
            train(model, replay_buffer, epochs=EPOCHS_PER_ITERATION, batch_size=BATCH_SIZE)
            
            # 3. Save
            torch.save(model.state_dict(), "model.pth")
            print("  Model saved.")
            
    except KeyboardInterrupt:
        print("\nStopping training...")
