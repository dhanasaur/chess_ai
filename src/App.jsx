import React, { useState } from "react";
import { Chess } from "chess.js";
import { Chessboard } from "react-chessboard";

export default function App() {
    const [game, setGame] = useState(new Chess());
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Helper to make a move safely and update state
    const safelyMakeMove = (gameCopy, move) => {
        try {
            const result = gameCopy.move(move);
            return result;
        } catch (e) {
            return null;
        }
    };

    function onDrop(sourceSquare, targetSquare) {
        if (loading || game.isGameOver()) return false;

        const gameCopy = new Chess(game.fen());
        const move = safelyMakeMove(gameCopy, {
            from: sourceSquare,
            to: targetSquare,
            promotion: "q", // always promote to queen to clean up simplicity
        });

        if (move === null) return false;

        setGame(gameCopy);

        // Trigger AI response
        if (!gameCopy.isGameOver()) {
            getPuterMove(gameCopy);
        }
        return true;
    }

    async function getPuterMove(currentGameState) {
        setLoading(true);
        setError(null);

        try {
            console.log("Asking Local AI...");
            const response = await fetch('http://localhost:5000/move', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ fen: currentGameState.fen() }),
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.statusText}`);
            }

            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            console.log("AI response:", data);
            
            const moveUci = data.move; 
            
            const gameCopy = new Chess(currentGameState.fen());
            // python-chess returns UCI (e.g. e2e4), chess.js .move() handles generic objects or SAN
            // we can pass from/to from UCI
            const fromSquare = moveUci.substring(0, 2);
            const toSquare = moveUci.substring(2, 4);
            const promotion = moveUci.length > 4 ? moveUci.substring(4, 5) : undefined;

            const aiMove = safelyMakeMove(gameCopy, {
                from: fromSquare,
                to: toSquare,
                promotion: promotion || 'q'
            });

            if (aiMove) {
                setGame(gameCopy);
            } else {
                setError(`AI suggested an invalid move: "${moveUci}".`);
                console.error("Invalid move:", moveUci);
            }

        } catch (err) {
            console.error(err);
            setError("Error communicating with Local AI: " + (err.message || err));
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="app-container">
            <h1>Chess AI vs Puter (Gemini)</h1>

            <div className="key-status">
                Powered by Puter.js
            </div>

            {error && <div className="error-message">{error}</div>}

            <div className="board-container">
                <Chessboard
                    position={game.fen()}
                    onPieceDrop={onDrop}
                    boardWidth={500}
                    customDarkSquareStyle={{ backgroundColor: '#779556' }}
                    customLightSquareStyle={{ backgroundColor: '#ebecd0' }}
                />
            </div>

            <div className="status-panel">
                {loading && <div className="loading">AI is thinking...</div>}
                {game.isGameOver() && <div className="game-over">
                    Game Over over! Winner: {game.isCheckmate() ? (game.turn() === 'w' ? "Black" : "White") : "Draw"}
                </div>}
            </div>

            <button className="reset-btn" onClick={() => {
                setGame(new Chess());
                setLoading(false);
                setError(null);
            }}>
                Reset Game
            </button>

            <style>{`
        .app-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 20px;
          min-height: 100vh;
          background: #1e1e1e;
          color: white;
          padding: 40px;
          font-family: 'Inter', sans-serif;
        }
        .key-status {
          background: #2a2a2a;
          padding: 8px 16px;
          border-radius: 6px;
          font-size: 0.9rem;
          color: #888;
          border: 1px solid #333;
        }
        .error-message {
          background: #ff444433;
          border: 1px solid #ff4444;
          color: #ffcccc;
          padding: 10px;
          border-radius: 6px;
        }
        .board-container {
          border: 5px solid #333;
          border-radius: 4px;
        }
        .game-over {
          font-size: 1.5rem;
          color: #4ade80;
          font-weight: bold;
        }
        .loading {
          color: #60a5fa;
          font-style: italic;
        }
        .reset-btn {
          margin-top: 20px;
          background: #3b82f6;
          color: white;
          border: none;
          padding: 10px 20px;
          border-radius: 6px;
          cursor: pointer;
          font-size: 1rem;
          font-weight: 600;
        }
        .reset-btn:hover {
          background: #2563eb;
        }
      `}</style>
        </div>
    );
}
