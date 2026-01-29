# Chess AI Project

This project consists of a **React/Vite Frontend** and a **Python/Flask Backend**.

## 🚀 Getting Started (Windows)

The easiest way to run the project is using the automated script:

1.  **Double-click `run_project.bat`** in the root directory.
2.  The script will automatically:
    *   Find your Python installation.
    *   Create a virtual environment (`venv`).
    *   Install all Python dependencies.
    *   Install Node.js dependencies (if missing).
    *   Launch the Backend Server (Port 5000).
    *   Launch the Frontend (Port 5173).

### Troubleshooting "Python Not Found"
If the script closes immediately or says "Python not found":
1.  Ensure Python is installed from [python.org](https://www.python.org/downloads/).
2.  **Important**: Check the box **"Add Python to PATH"** during installation.
3.  If already installed, type "Manage App Execution Aliases" in Windows Search and toggle **OFF** the aliases for "python.exe" and "python3.exe" (this generates empty files that cause issues).

## Manual Setup

If you prefer running commands manually:

### 1. Backend (Python)
```bash
cd python_ai
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

### 2. Frontend (Node.js)
```bash
npm install
npm run dev
```
