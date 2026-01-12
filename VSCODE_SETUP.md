# VS Code Setup Guide

This guide will help you set up and run the FastAPI Auth Service in VS Code.

## Quick Start

1. **Open the project:**
   ```bash
   code .
   ```

2. **Select Python interpreter:**
   - Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
   - Type: `Python: Select Interpreter`
   - Choose: `./venv/Scripts/python.exe` (Windows) or `./venv/bin/python` (Mac/Linux)

3. **Run the application:**
   - Press `F5` to start debugging
   - Or use the Run menu → Start Debugging
   - Select "Python: FastAPI" configuration

4. **Access the API:**
   - Open browser: http://localhost:8000/docs

## Detailed Setup

### Step 1: Install VS Code Extensions

Install these recommended extensions:

1. **Python** (by Microsoft)
   - Provides Python language support
   - Install from: Extensions view (`Ctrl+Shift+X`)

2. **Pylance** (by Microsoft)
   - Provides fast, feature-rich language support
   - Usually installed with Python extension

3. **Python Debugger** (by Microsoft)
   - Provides debugging support
   - Usually installed with Python extension

### Step 2: Configure Python Interpreter

1. Open Command Palette: `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: `Python: Select Interpreter`
3. Select the virtual environment:
   - Windows: `.\venv\Scripts\python.exe`
   - Mac/Linux: `./venv/bin/python`

### Step 3: Running the Application

#### Method 1: Using Debugger (Recommended)

1. **Set breakpoints** (optional):
   - Click in the left margin next to line numbers
   - Red dots indicate breakpoints

2. **Start debugging:**
   - Press `F5`
   - Or: Run → Start Debugging
   - Or: Click the play button in the Debug panel

3. **Select configuration:**
   - Choose "Python: FastAPI" for development (with reload)
   - Choose "Python: FastAPI (Production)" for production mode

4. **Debug controls:**
   - `F5` - Continue
   - `F10` - Step Over
   - `F11` - Step Into
   - `Shift+F11` - Step Out
   - `Ctrl+Shift+F5` - Restart
   - `Shift+F5` - Stop

#### Method 2: Using Integrated Terminal

1. **Open terminal:**
   - Press `` Ctrl+` `` (backtick)
   - Or: View → Terminal

2. **Activate virtual environment** (if not already active):
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Run the server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Method 3: Using Tasks

1. **Open Command Palette:**
   - Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)

2. **Run task:**
   - Type: `Tasks: Run Task`
   - Select: "Run FastAPI Server"

3. **Available tasks:**
   - `Run FastAPI Server` - Start the development server
   - `Install Dependencies` - Install packages from requirements.txt
   - `Initialize Database` - Initialize database tables

### Step 4: Accessing the API

Once the server is running, access:

- **API Root:** http://localhost:8000
- **Interactive Docs (Swagger):** http://localhost:8000/docs
- **Alternative Docs (ReDoc):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health
- **OpenAPI JSON:** http://localhost:8000/api/v1/openapi.json

## Debugging Tips

### Setting Breakpoints

1. Click in the left margin (gutter) next to line numbers
2. Red dot indicates an active breakpoint
3. Right-click breakpoint for options:
   - Edit Breakpoint → Add condition
   - Edit Breakpoint → Add logpoint

### Debug Console

- View variables and expressions
- Execute Python code in the current context
- Accessible from: View → Debug Console

### Watch Variables

- Add variables to watch panel
- Monitor values as you step through code
- Right-click variable → Add to Watch

### Debugging Configuration

The `.vscode/launch.json` file contains two configurations:

1. **Python: FastAPI** (Development)
   - Hot-reload enabled (`--reload`)
   - Best for development

2. **Python: FastAPI (Production)**
   - No hot-reload
   - Best for testing production behavior

## Troubleshooting

### Issue: Python interpreter not found

**Solution:**
1. Ensure virtual environment is created
2. Select interpreter manually: `Ctrl+Shift+P` → `Python: Select Interpreter`

### Issue: Module not found errors

**Solution:**
1. Ensure virtual environment is activated
2. Install dependencies: `pip install -r requirements.txt`
3. Check `PYTHONPATH` in launch.json

### Issue: Port already in use

**Solution:**
1. Change port in launch.json or command:
   ```bash
   uvicorn app.main:app --reload --port 8001
   ```
2. Or stop the process using port 8000

### Issue: Database connection errors

**Solution:**
1. Check `.env` file exists
2. Verify `DATABASE_URL` is correct
3. For SQLite: ensure write permissions
4. For PostgreSQL: ensure service is running

## VS Code Settings

The workspace includes optimized settings in `.vscode/settings.json`:

- **Python path:** Points to virtual environment
- **Auto-formatting:** Black formatter on save
- **Linting:** Flake8 enabled
- **Type checking:** Basic mode enabled
- **Auto imports:** Enabled

## Keyboard Shortcuts

- `F5` - Start/Continue debugging
- `Ctrl+F5` - Run without debugging
- `Shift+F5` - Stop debugging
- `F9` - Toggle breakpoint
- `F10` - Step over
- `F11` - Step into
- `Shift+F11` - Step out
- `Ctrl+Shift+P` - Command Palette
- `` Ctrl+` `` - Toggle terminal

## Additional Resources

- [VS Code Python Documentation](https://code.visualstudio.com/docs/python/python-tutorial)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
