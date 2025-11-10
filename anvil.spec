# PyInstaller spec file for ANVIL
# Build with: pyinstaller anvil.spec

import sys
from pathlib import Path

block_cipher = None

# Collect all data files
datas = [
    # Include .streamlit config if it exists
    # Add any future data assets here
]

# Analysis: Find all Python files and dependencies
a = Analysis(
    ['src/anvil/web_app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'streamlit',
        'streamlit.web.cli',
        'streamlit.runtime.scriptrunner.magic_funcs',
        'anthropic',
        'openai',
        'faiss',
        'tiktoken',
        'git',
        'unidiff',
        'rapidfuzz',
        'yaml',
        'typer',
        'rich',
        'numpy',
        'anvil.llm',
        'anvil.indexer',
        'anvil.chunker',
        'anvil.patcher',
        'anvil.settings',
        'anvil.tools.registry',
        'anvil.tools.run_tools',
        'altair',
        'pandas',
        'pyarrow',
        'pydeck',
        'PIL',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ANVIL',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Hide console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon path here if you have one: 'assets/anvil.ico'
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ANVIL',
)
