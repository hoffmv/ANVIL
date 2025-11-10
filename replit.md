# ANVIL — Local Code Refiner

## Overview
ANVIL is a local code refiner that hardens any codebase into a working product. It works with LM Studio's `gpt-oss-20b` model for AI-powered code analysis and patching. The tool provides intelligent repository indexing, semantic search, patch generation, and automated testing.

## Project State
**Status**: Initial MVP complete  
**Date**: November 10, 2025  
**Mode**: Mock mode (for Replit development)

## Recent Changes
- Created complete project structure with modular architecture
- Implemented core LLM client with mock/local mode support
- Built FAISS-based vector indexing for semantic code search
- Added token-aware text chunking with tiktoken
- Implemented git-based patcher for safe diff application
- Created CLI tools: agent (index/auto-fix) and chat interfaces
- Added comprehensive documentation and configuration files

## Project Architecture

### Core Components
- **llm.py**: LLM client supporting mock mode (Replit) and local mode (LM Studio)
- **indexer.py**: FAISS vector search over repository code and documentation
- **chunker.py**: Token-aware text splitting with configurable overlap
- **patcher.py**: Safe unified diff application with git integration
- **agent.py**: Main orchestrator for index and auto-fix workflows
- **chat.py**: Interactive chat interface for code refinement
- **tools/test_tools.py**: pytest integration for test automation

### Directory Structure
```
ANVIL/
├── src/anvil/          # Core Python package
│   ├── agent.py        # CLI orchestrator
│   ├── chat.py         # Interactive chat
│   ├── llm.py          # LLM client
│   ├── indexer.py      # Vector search
│   ├── chunker.py      # Text chunking
│   ├── patcher.py      # Git patching
│   └── tools/          # Tooling integrations
├── requirements.txt    # Python dependencies
├── pyproject.toml      # Project metadata
├── .env.example        # Configuration template
└── README.md           # User documentation
```

## Key Features
1. **Dual Mode Operation**: Mock mode for testing, local mode for LM Studio
2. **Semantic Search**: FAISS-powered vector indexing of codebases
3. **Smart Chunking**: Token-aware text splitting with overlap
4. **Safe Patching**: Git-integrated unified diff application
5. **Test Automation**: Integrated pytest execution and validation
6. **CLI Tools**: Index, auto-fix, and chat commands

## Usage

### Index a Repository
```bash
python -m anvil.agent --repo . index
```

### Chat with Codebase
```bash
python -m anvil.chat --repo .
```

### Auto-fix Workflow
```bash
python -m anvil.agent --repo . --objective "improve code quality" auto
```

## Configuration
- **ANVIL_LLM_MODE**: Set to "mock" (default) or "local"
- **LM_STUDIO_BASE_URL**: LM Studio server URL (local mode only)
- **MODEL_ID**: Model name (default: gpt-oss-20b)

## Dependencies
- Python 3.11+
- openai (LM Studio client)
- faiss-cpu (vector search)
- tiktoken (token counting)
- GitPython (git operations)
- typer, rich (CLI/UI)
- rapidfuzz (fuzzy matching)

## Export Path
1. Develop and test in Replit (mock mode)
2. Commit and push to GitHub
3. Clone to local PC
4. Set ANVIL_LLM_MODE=local
5. Connect to LM Studio server
6. Run with full AI capabilities

## User Preferences
- Clean, modular architecture following spec
- Comprehensive error handling and logging
- Rich terminal output with colors
- Safe git operations with dedicated branches
