# ANVIL — Local Code Refiner

## Overview
ANVIL is a local code refiner that hardens any codebase into a working product. It works with LM Studio's `gpt-oss-20b` model for AI-powered code analysis and patching. The tool provides intelligent repository indexing, semantic search, patch generation, and automated testing.

## Project State
**Status**: Web application MVP complete  
**Date**: November 10, 2025  
**Mode**: Mock mode (for Replit development)
**Interface**: Streamlit web application

## Recent Changes
- **Created Windows installer package** using PyInstaller + Inno Setup for standalone distribution
- **Transformed into web application** using Streamlit for browser-based access
- Built comprehensive multi-language registry supporting 40+ file types
- Added intelligent tool detection for 25+ languages (Python, JS/TS, Go, Rust, Java, etc.)
- Implemented cross-platform command execution (Windows + POSIX support)
- Created interactive web UI with Chat, Review, and Status tabs
- Enhanced agent with registry-driven lint/test/build validation pipeline
- Added /review command for static analysis
- Improved capabilities detection banner showing available languages/tools
- Added multi-provider LLM support (Local, OpenAI, Anthropic, Custom)
- Created persistent settings system with UI configuration

## Project Architecture

### Core Components
- **web_app.py**: Streamlit web interface with chat, review, and status tabs
- **llm.py**: LLM client supporting mock mode (Replit) and local mode (LM Studio)
- **indexer.py**: FAISS vector search over repository code and documentation
- **chunker.py**: Token-aware text splitting with configurable overlap
- **patcher.py**: Safe unified diff application with git integration
- **agent.py**: Main orchestrator for index and auto-fix workflows
- **chat.py**: CLI chat interface for code refinement
- **tools/registry.py**: Multi-language detection and tool mapping (40+ file types)
- **tools/run_tools.py**: Cross-platform command execution

### Directory Structure
```
ANVIL/
├── src/anvil/          # Core Python package
│   ├── web_app.py      # Streamlit web interface
│   ├── agent.py        # CLI orchestrator
│   ├── chat.py         # CLI chat interface
│   ├── llm.py          # LLM client
│   ├── indexer.py      # Vector search
│   ├── chunker.py      # Text chunking
│   ├── patcher.py      # Git patching
│   └── tools/          # Tooling integrations
│       ├── registry.py # Language/tool detection
│       └── run_tools.py# Command execution
├── requirements.txt    # Python dependencies
├── pyproject.toml      # Project metadata
├── .env.example        # Configuration template
└── README.md           # User documentation
```

## Key Features
1. **Web Application**: Browser-based interface with Streamlit (accessible via Preview tab)
2. **Multi-Language Support**: 40+ file types across 25+ languages
3. **Intelligent Tool Detection**: Automatically finds linters, test runners, build tools
4. **Semantic Search**: FAISS-powered vector indexing of codebases
5. **Interactive Chat**: Ask questions and refine code through conversational interface
6. **Static Analysis**: /review command runs linters and AI code review
7. **Registry-Driven Validation**: Automatic lint/test/build after patches
8. **Cross-Platform**: Works on Windows and POSIX systems

## Usage

### Web Interface (Recommended)
Click the **Preview** tab in Replit or press the **Run** button to launch the web app. The interface provides:
- **Chat Tab**: Conversational code refinement
- **Review Tab**: Static analysis and linting
- **Status Tab**: Repository metrics and detected capabilities

### CLI Mode (Advanced)
```bash
# Chat interface
python -m anvil.chat --repo .

# Index repository
python -m anvil.agent --repo . index

# Auto-fix workflow
python -m anvil.agent --repo . --objective "improve code quality" auto
```

## Configuration

### LLM Provider Settings (Web UI)
ANVIL provides a Settings menu in the web interface to configure your LLM provider:

**Available Providers:**
1. **Local (Default)** - LM Studio with gpt-oss-20b
   - Base URL: http://localhost:1234/v1
   - Model: gpt-oss-20b (configurable)
   
2. **OpenAI** - Cloud API with API key
   - Models: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo
   
3. **Anthropic** - Cloud API with API key
   - Models: claude-3-5-sonnet, claude-3-opus, claude-3-sonnet, claude-3-haiku
   
4. **Custom** - Any OpenAI-compatible API
   - Configure custom base URL and model

**Settings Storage:**
- Settings persist to `~/.anvil/config.json`
- File permissions automatically set to 0o600 (user read/write only)
- **Security Note**: API keys are stored in plaintext - rely on OS file permissions

**Legacy Environment Variables:**
- **ANVIL_LLM_MODE**: Set to "mock" or "local" (overridden by UI settings)
- **LM_STUDIO_BASE_URL**: LM Studio server URL
- **MODEL_ID**: Model name

## Dependencies
- Python 3.11+
- **streamlit** (web interface)
- openai (LM Studio client)
- faiss-cpu (vector search)
- tiktoken (token counting)
- GitPython (git operations)
- typer, rich (CLI/UI)
- rapidfuzz (fuzzy matching)

## Export and Distribution

### For End Users (Windows Installer)
1. Build installer on Windows: `python build_installer.py`
2. Distribute `ANVIL-Setup-1.0.0.exe` to users
3. Users double-click to install
4. ANVIL launches with web UI, configure LLM in Settings
5. No Python installation required

### For Developers (From Source)
1. Develop and test in Replit (mock mode)
2. Commit and push to GitHub
3. Clone to local PC
4. Install dependencies: `pip install -r requirements.txt`
5. Launch: `streamlit run src/anvil/web_app.py --server.port 5000`
6. Configure LLM provider via Settings UI

### Building Windows Installer
See [BUILD_INSTALLER.md](BUILD_INSTALLER.md) for complete instructions:
- Requires PyInstaller and Inno Setup
- Creates standalone executable (~500MB)
- Bundles all dependencies
- No Python installation needed on target machines

## User Preferences
- Clean, modular architecture following spec
- Comprehensive error handling and logging
- Rich terminal output with colors
- Safe git operations with dedicated branches
