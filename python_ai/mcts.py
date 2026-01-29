import math
import torch
import chess
import numpy as np
from chess_utils import board_to_tensor, move_to_index, index_to_move

class MCTSNode:
    def __init__(self, parent=None, prior_prob=0):
        self.parent = parent
        self.children = {} # map move -> MCTSNode
        self.visit_count = 0
        self.value_sum = 0
        self.prior_prob = prior_prob # P(s, a)
        
    @property
    def value_avg(self):
        if self.visit_count == 0:
            return 0
        return self.value_sum / self.visit_count
        
    def ucb_score(self, cpuct=1.0):
        # Q(s, a) + U(s, a)
        u = cpuct * self.prior_prob * math.sqrt(self.parent.visit_count) / (1 + self.visit_count)
        return self.value_avg + u

class MCTS:
    def __init__(self, model, num_simulations=50, cpuct=1.0, device='cpu'):
        self.model = model
        self.num_simulations = num_simulations
        self.cpuct = cpuct
        self.device = device
        
    def search(self, board, add_noise=False, dirichlet_alpha=0.3, dirichlet_eps=0.25):
        root = MCTSNode()
        
        # Expand root immediately
        self._expand(root, board)
        
        # Add Dirichlet noise to root for exploration (only during training/self-play)
        if add_noise and root.children:
            moves = list(root.children.keys())
            noise = np.random.dirichlet([dirichlet_alpha] * len(moves))
            for i, move in enumerate(moves):
                root.children[move].prior_prob = (1 - dirichlet_eps) * root.children[move].prior_prob + dirichlet_eps * noise[i]
        
        for _ in range(self.num_simulations):
            node = root
            search_board = board.copy()
            
            # Selection
            while node.children and not search_board.is_game_over():
                # Select child with highest UCB score
                move, node = max(node.children.items(), key=lambda item: item[1].ucb_score(self.cpuct))
                search_board.push(move)
                
            # Expansion & Evaluation
            value = 0
            if not search_board.is_game_over():
                value = self._expand(node, search_board) # Value from neural net
            else:
                # Terminal state value
                outcome = search_board.outcome()
                if outcome.winner is None:
                    value = 0 # Draw
                elif outcome.winner == board.turn:
                    # If the current player (start of search/root) won...
                    # Wait, let's trace carefully.
                    # value is for the player who just moved to reach this state.
                    # No, usually value is V(s), how good is s for the player whose turn it is.
                    # If game over, s is terminal.
                    # If search_board.turn (current player) lost (previous player won)...
                    # Then V(s) is -1.
                    # If winner == search_board.turn, then V(s) is +1 (shouldn't happen in chess as you can't win on your turn start)
                    
                    # Correct logic:
                    # search_board.outcome().winner returns the color of the winner.
                    # if winner == search_board.turn --> This player WON. (This is V(s) = 1)
                    # BUT in chess, you win by checkmating, so the game ends after your move.
                    # The turn passes to the opponent who has no moves.
                    # So search_board.turn is the LOSER.
                    value = -1 
                else: 
                     value = 1
                     
                # Actually, simpler:
                # If winner is White, value = 1. If winner is Black, value = -1.
                # But we need it relative to the current player 'search_board.turn'.
                # If winner == White and turn == White: +1
                # If winner == White and turn == Black: -1
                if outcome.winner == chess.WHITE:
                    val_absolute = 1
                else:
                    val_absolute = -1
                
                if search_board.turn == chess.WHITE:
                    value = val_absolute
                else:
                    value = -val_absolute

            
            # Backpropagation
            # Flip value at each level because it's a zero-sum game (alternating turns)
            while node is not None:
                node.visit_count += 1
                node.value_sum += value
                node = node.parent
                value = -value # Toggle perspective
                
        return root

    def _expand(self, node, board):
        # Get predictions from model
        tensor = board_to_tensor(board).to(self.device)
        self.model.eval()
        with torch.no_grad():
            policy_logits, value = self.model(tensor)
            
        policy_probs = torch.exp(policy_logits).cpu().numpy()[0] # Shape (4096,)
        value = value.item()
        
        # Mask illegal moves and normalize
        legal_moves = list(board.legal_moves)
        policy_sum = 0
        
        for move in legal_moves:
            idx = move_to_index(move)
            if idx < 4096:
                prob = policy_probs[idx]
                node.children[move] = MCTSNode(parent=node, prior_prob=prob)
                policy_sum += prob
                
        # Re-normalize prior probabilities for valid children
        if policy_sum > 0:
            for move, child in node.children.items():
                child.prior_prob /= policy_sum
        else:
            # Fallback if uninitialized model predicts 0 everywhere likely
            prob = 1.0 / len(legal_moves)
            for move in legal_moves:
                idx = move_to_index(move)
                if idx < 4096:
                     node.children[move] = MCTSNode(parent=node, prior_prob=prob)

        return value

    def get_action_prob(self, root, temperature=1.0):
        visits = [child.visit_count for child in root.children.values()]
        moves = list(root.children.keys())
        
        if temperature == 0:
            best_idx = np.argmax(visits)
            probs = np.zeros(len(visits))
            probs[best_idx] = 1.0
            return moves, probs
            
        visits = np.array(visits, dtype=float)
        
        # Power by 1/temp
        visits = visits ** (1.0 / temperature)
        probs = visits / np.sum(visits)
        return moves, probs
