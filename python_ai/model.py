import torch
import torch.nn as nn
import torch.nn.functional as F

class ChessNet(nn.Module):
    def __init__(self, num_res_blocks=4, num_channels=64):
        super(ChessNet, self).__init__()
        
        # Input: 8x8 board with standard piece representation
        # We'll use a simplified input representation for now:
        # Channels: 
        # 0-5: White pieces (P, N, B, R, Q, K)
        # 6-11: Black pieces (P, N, B, R, Q, K)
        # 12: Repetitions (0 or 1) - Optional, simplified for now
        # 13: Color to move (all 1 for white, all 0 for black) - Optional
        
        # Total input channels = 12 (pieces) + 2 (aux) = 14 (approx, using 12+ for simplicity first)
        self.input_channels = 12 
        
        self.conv_input = nn.Conv2d(self.input_channels, num_channels, kernel_size=3, padding=1)
        self.bn_input = nn.BatchNorm2d(num_channels)
        
        self.res_blocks = nn.ModuleList([
            ResBlock(num_channels) for _ in range(num_res_blocks)
        ])
        
        # Policy Head
        # Output: Probability of each move. 
        # For simplicity in this raw implementation, we might output a flattened probability 
        # or just raw logits that we map to valid moves. 
        # AlphaZero uses 73 channels for move representation (complex), 
        # we might simplify to 8*8*73 or just masking.
        # Let's map to 4672 possible moves (approx max moves in chess from one square to another including promotions)
        # Or simplistic: 64*64 source-dest pairs (4096).
        self.policy_conv = nn.Conv2d(num_channels, 32, kernel_size=1)
        self.policy_bn = nn.BatchNorm2d(32)
        self.policy_fc = nn.Linear(32 * 8 * 8, 4096) # Simplified move space: src(64) * dst(64)
        
        # Value Head
        # Output: scalar [-1, 1] evaluation
        self.value_conv = nn.Conv2d(num_channels, 3, kernel_size=1)
        self.value_bn = nn.BatchNorm2d(3)
        self.value_fc1 = nn.Linear(3 * 8 * 8, 32)
        self.value_fc2 = nn.Linear(32, 1)

    def forward(self, x):
        # x shape: [batch_size, input_channels, 8, 8]
        x = F.relu(self.bn_input(self.conv_input(x)))
        
        for res_block in self.res_blocks:
            x = res_block(x)
            
        # Policy Head
        p = F.relu(self.policy_bn(self.policy_conv(x)))
        p = p.view(-1, 32 * 8 * 8)
        p = self.policy_fc(p)
        p = F.log_softmax(p, dim=1) # Log probabilities
        
        # Value Head
        v = F.relu(self.value_bn(self.value_conv(x)))
        v = v.view(-1, 3 * 8 * 8)
        v = F.relu(self.value_fc1(v))
        v = torch.tanh(self.value_fc2(v))
        
        return p, v

class ResBlock(nn.Module):
    def __init__(self, num_channels):
        super(ResBlock, self).__init__()
        self.conv1 = nn.Conv2d(num_channels, num_channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(num_channels)
        self.conv2 = nn.Conv2d(num_channels, num_channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(num_channels)

    def forward(self, x):
        residual = x
        x = F.relu(self.bn1(self.conv1(x)))
        x = self.bn2(self.conv2(x))
        x += residual
        x = F.relu(x)
        return x
