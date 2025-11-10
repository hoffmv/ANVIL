# Building ANVIL Windows Installer

This guide explains how to create a Windows installer for ANVIL that can be distributed and installed on any Windows computer.

## Prerequisites

### On Windows (Recommended)

1. **Python 3.11+** installed
2. **PyInstaller** - Installed automatically by build script
3. **Inno Setup** - Download from https://jrsoftware.org/isinfo.php
   - Install to default location: `C:\Program Files (x86)\Inno Setup 6\`

### On Linux/Mac (Executable Only)

You can build the executable on Linux/Mac, but the final installer (.exe) requires Inno Setup on Windows.

## Quick Start

### Option 1: Automated Build (Recommended)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the build script
python build_installer.py
```

This will:
1. Check all requirements
2. Clean previous builds
3. Build the standalone executable with PyInstaller
4. Create the Windows installer with Inno Setup
5. Output `ANVIL-Setup-1.0.0.exe` in `dist/installer/`

### Option 2: Manual Build

#### Step 1: Install PyInstaller

```bash
pip install pyinstaller
```

#### Step 2: Build Executable

```bash
pyinstaller --clean anvil.spec
```

This creates:
- `dist/ANVIL/ANVIL.exe` - The standalone executable
- `dist/ANVIL/` - All required dependencies bundled together

#### Step 3: Build Installer (Windows Only)

```bash
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

This creates:
- `dist/installer/ANVIL-Setup-1.0.0.exe` - The Windows installer

## What Gets Bundled

The installer includes:
- ✓ ANVIL executable (no Python required)
- ✓ All Python dependencies (OpenAI, Anthropic, Streamlit, FAISS, etc.)
- ✓ Multi-language support (40+ file types)
- ✓ Settings UI for LLM configuration
- ✓ All tools and capabilities

## Installation for End Users

### Installing ANVIL

1. Download `ANVIL-Setup-1.0.0.exe`
2. Double-click to run the installer
3. Follow the installation wizard
4. Launch ANVIL from the Start Menu or Desktop shortcut

### First Launch

1. ANVIL opens in your default web browser
2. Click **Settings** in the sidebar to configure your LLM:
   - **Local** (default): Configure LM Studio connection
   - **OpenAI**: Enter your API key
   - **Anthropic**: Enter your API key
   - **Custom**: Configure custom OpenAI-compatible endpoint

### Installation Location

ANVIL is installed per-user (no admin privileges required):
```
C:\Users\YourName\AppData\Local\ANVIL\
```

### Configuration Storage

Settings are stored in:
```
C:\Users\YourName\.anvil\config.json
```

This file contains:
- LLM provider selection
- API keys (if using cloud providers)
- Model preferences

**Security Note**: API keys are stored in plaintext with restricted file permissions (0o600).

## Distribution

The final installer (`ANVIL-Setup-1.0.0.exe`) is a single file that:
- Contains everything needed to run ANVIL
- Works on Windows 10/11 (x64)
- Requires no Python installation
- Requires no internet connection (except for cloud LLM providers)

### File Sizes

- Executable: ~500MB (includes all Python dependencies)
- Installer: ~250MB (compressed)

## Customization

### Changing the Icon

1. Create or obtain an `.ico` file (256x256 recommended)
2. Update `anvil.spec`:
   ```python
   icon='assets/anvil.ico'
   ```

### Changing Version Number

Update `installer.iss`:
```ini
#define MyAppVersion "1.0.0"
```

### Adding License

Place your `LICENSE` file in the root directory. It will be shown during installation.

## Troubleshooting

### PyInstaller Errors

**Issue**: Missing modules in executable
```
Solution: Add missing modules to hiddenimports in anvil.spec
```

**Issue**: Executable too large
```
Solution: Disable UPX compression or exclude unnecessary dependencies
```

### Inno Setup Errors

**Issue**: ISCC.exe not found
```
Solution: Install Inno Setup to: C:\Program Files (x86)\Inno Setup 6\
```

**Issue**: Files not found during compilation
```
Solution: Run PyInstaller first to create dist/ANVIL/ directory
```

### Runtime Errors

**Issue**: Streamlit not starting
```
Solution: Ensure all Streamlit dependencies are in hiddenimports
```

**Issue**: Settings not persisting
```
Solution: Run installer with normal user privileges (not admin)
         Settings are stored in user home directory
```

## Advanced Configuration

### Build for Specific Python Version

```bash
# Use specific Python version
C:\Python311\python.exe build_installer.py
```

### Debug Mode

Enable console window in `anvil.spec`:
```python
console=True  # Shows console for debugging
```

### Code Signing (Optional)

To sign your installer:
1. Obtain a code signing certificate
2. Update `anvil.spec`:
   ```python
   codesign_identity='Your Certificate Name'
   ```

## Testing the Installer

### Smoke Test Checklist

Before distributing, validate on a clean Windows VM:

**Installation:**
- [ ] Installer runs without admin elevation
- [ ] Installs to `%LOCALAPPDATA%\ANVIL\`
- [ ] Creates Start Menu shortcuts
- [ ] Creates Desktop icon (if selected)

**First Launch:**
- [ ] ANVIL.exe starts successfully
- [ ] Web UI opens in default browser
- [ ] Settings sidebar is accessible
- [ ] No missing dependencies or import errors

**Core Features:**
- [ ] Can select LLM provider (Local/OpenAI/Anthropic/Custom)
- [ ] Settings persist after restart
- [ ] Repository indexing works
- [ ] Chat interface is functional
- [ ] Review tab executes correctly
- [ ] Status tab shows capabilities

**Uninstallation:**
- [ ] Uninstaller runs successfully
- [ ] Application directory is removed
- [ ] Start Menu shortcuts are removed
- [ ] User settings in `~/.anvil/` are preserved (optional cleanup)

**Security:**
- [ ] Config file has proper permissions (0o600)
- [ ] API keys not visible in logs
- [ ] No elevation prompts during normal operation

## Support

For issues with:
- **Building**: Check PyInstaller documentation
- **Installer**: Check Inno Setup documentation  
- **ANVIL**: See main README.md
