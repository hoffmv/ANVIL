# ANVIL — Local Code Refiner

**Tagline:** Harden any codebase into a working product.

**Purpose:** Point ANVIL at a repo; it will index, chat, patch with unified diffs, and test.

## Features

- **Web Interface**: Browser-based UI with Streamlit for easy access
- **Multi-Provider LLM Support**: Local (LM Studio), OpenAI, Anthropic, or custom APIs
- **Multi-Language Support**: 40+ file types across 25+ languages
- **Repository Indexing**: FAISS-based vector search over code and documentation
- **Intelligent Patching**: Apply unified diff patches with git integration
- **Test Integration**: Automatic pytest execution and validation
- **Chat Interface**: Interactive refinement and objective setting
- **Windows Installer**: One-click installation for easy distribution
- **Mock Mode**: Test and develop without LLM (perfect for Replit)

## Architecture

```
ANVIL
├─ src/anvil/
│  ├─ agent.py          # Orchestrator: plan → retrieve → reason → patch → test
│  ├─ llm.py            # LM Studio client (OpenAI-compatible)
│  ├─ chunker.py        # Token-aware chunking
│  ├─ indexer.py        # FAISS vector index over repo
│  ├─ patcher.py        # Apply unified-diff patches safely
│  ├─ chat.py           # Chat loop
│  └─ tools/
│     └─ test_tools.py  # pytest integration
├─ requirements.txt
├─ pyproject.toml
└─ .env.example
```

## Quickstart (Replit)

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment (uses mock mode by default):
   ```bash
   cp .env.example .env
   ```

3. Index the current repository:
   ```bash
   python -m anvil.agent --repo . index
   ```

4. Chat with your codebase:
   ```bash
   python -m anvil.chat --repo .
   ```

5. Auto-fix workflow (with mock LLM):
   ```bash
   python -m anvil.agent --repo . --objective "improve code quality" auto
   ```

## Setup (Local PC with LM Studio)

1. **LM Studio Setup**
   - Start server: `Settings → Local Server` → **Enable**
   - **Base URL:** `http://localhost:1234/v1`
   - **Model name:** `gpt-oss-20b`

2. **Project Bootstrap** (Windows)
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -U pip wheel
   pip install -r requirements.txt
   ```

3. **Configure for Local Mode**
   ```bash
   cp .env.example .env
   # Edit .env: Set ANVIL_LLM_MODE=local
   ```

4. **Index and Refine**
   ```bash
   # Index a repository
   python -m anvil.agent --repo C:\Programs\SABRE index
   
   # Chat about the repo
   python -m anvil.chat --repo C:\Programs\SABRE
   
   # Auto-fix with objective
   python -m anvil.agent --repo C:\Programs\SABRE --objective "fix failing tests" auto
   ```

## Configuration

See `.env.example` for all configuration options:

- **LLM Settings**: Mode (mock/local), model ID, base URL
- **Chunking**: Token limits, overlap settings
- **Retrieval**: Top-K results, hybrid search weight
- **Tools**: Test commands, linting tools
- **Safety**: Git branch creation, auto-stash

## Usage Recipes

- **Kill context explosions:**
  ```bash
  python -m anvil.agent --repo . --objective "Replace exec() with safe parsers" auto
  ```

- **Fix failing tests:**
  ```bash
  python -m anvil.agent --repo . --objective "Make all pytest tests pass" auto
  ```

- **Code review and chat:**
  ```bash
  python -m anvil.chat --repo .
  # Ask: "What are the main architectural patterns in this codebase?"
  ```

## How It Works

1. **Index**: ANVIL scans your repository and builds a FAISS vector index
2. **Retrieve**: Semantic search finds relevant code chunks for your objective
3. **Reason**: LLM analyzes context and proposes unified diff patches
4. **Patch**: Safely applies changes on a dedicated git branch
5. **Test**: Runs pytest to validate the changes

## Modes

### Mock Mode (Default)
- No external LLM calls
- Returns deterministic responses
- Perfect for CI/CD and testing
- Safe for Replit development

### Local Mode
- Connects to LM Studio
- Full AI-powered code refinement
- Requires local LLM server

## Installation Options

### Option 1: Windows Installer (Recommended for End Users)

**For users who want a simple one-click installation:**

1. Download `ANVIL-Setup-1.0.0.exe` from the releases page
2. Double-click to install
3. Launch ANVIL from the Start Menu or Desktop
4. Configure your LLM provider in Settings

**No Python or dependencies required!** The installer includes everything.

See [BUILD_INSTALLER.md](BUILD_INSTALLER.md) for building your own installer.

### Option 2: From Source (For Developers)

**From Replit:**
1. Push from Replit to GitHub
2. Clone on your PC
3. Install dependencies: `pip install -r requirements.txt`
4. Launch web interface: `streamlit run src/anvil/web_app.py --server.port 5000`

**From GitHub:**
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Launch web interface: `streamlit run src/anvil/web_app.py --server.port 5000`

## Notes

- Patches are applied on a dedicated branch `anvil/fix-auto`
- All changes are committed automatically
- If tests fail after a patch, iterate with refined objectives
- Works with any language that has proper file extensions

## Distribution

### Building Windows Installer

To create a Windows installer for distribution:

```bash
# Install build dependencies
pip install pyinstaller

# Run automated build script
python build_installer.py
```

This creates `dist/installer/ANVIL-Setup-1.0.0.exe` that can be distributed to users.

For detailed build instructions, see [BUILD_INSTALLER.md](BUILD_INSTALLER.md).

## Future Enhancements

- Advanced linting tools (ruff, eslint, mypy)
- Playwright smoke tests
- Map-reduce reasoning for large codebases
- Tree-sitter semantic parsing

---

**Built for developers who want local, deterministic, and powerful code refinement.**
