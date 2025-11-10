#!/usr/bin/env python3
"""
Build script for creating ANVIL Windows installer

This script automates the process of:
1. Building the executable with PyInstaller
2. Creating the Windows installer with Inno Setup

Requirements:
- PyInstaller: pip install pyinstaller
- Inno Setup: Download from https://jrsoftware.org/isinfo.php

Usage:
    python build_installer.py
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_step(step_num, message):
    print(f"\n{'='*60}")
    print(f"Step {step_num}: {message}")
    print('='*60)

def check_requirements():
    """Check if required tools are available"""
    print_step(1, "Checking requirements")
    
    # Check PyInstaller
    try:
        import PyInstaller
        print("✓ PyInstaller is installed")
    except ImportError:
        print("✗ PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller installed")
    
    # Check Inno Setup (Windows only)
    if sys.platform == 'win32':
        inno_path = Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe")
        if not inno_path.exists():
            print("✗ Inno Setup not found at:", inno_path)
            print("  Please download and install from: https://jrsoftware.org/isinfo.php")
            return False
        print("✓ Inno Setup is installed")
    else:
        print("⚠ Not on Windows - skipping Inno Setup check")
    
    return True

def clean_build():
    """Clean previous build artifacts"""
    print_step(2, "Cleaning previous builds")
    
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"  Removing {dir_name}/")
            shutil.rmtree(dir_name)
    
    print("✓ Clean complete")

def build_executable():
    """Build executable with PyInstaller"""
    print_step(3, "Building executable with PyInstaller")
    
    spec_file = "anvil.spec"
    if not os.path.exists(spec_file):
        print(f"✗ Spec file not found: {spec_file}")
        return False
    
    cmd = ["pyinstaller", "--clean", spec_file]
    print(f"  Running: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("✗ PyInstaller failed:")
        print(result.stderr)
        return False
    
    exe_path = Path("dist/ANVIL/ANVIL.exe")
    if not exe_path.exists():
        print(f"✗ Executable not found at: {exe_path}")
        return False
    
    print(f"✓ Executable built: {exe_path}")
    return True

def build_installer():
    """Build Windows installer with Inno Setup"""
    print_step(4, "Building Windows installer with Inno Setup")
    
    if sys.platform != 'win32':
        print("⚠ Skipping installer creation (not on Windows)")
        print("  To create installer, run this script on Windows with Inno Setup installed")
        return True
    
    iss_file = "installer.iss"
    if not os.path.exists(iss_file):
        print(f"✗ Inno Setup script not found: {iss_file}")
        return False
    
    inno_compiler = r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    if not os.path.exists(inno_compiler):
        print(f"✗ Inno Setup compiler not found: {inno_compiler}")
        return False
    
    cmd = [inno_compiler, iss_file]
    print(f"  Running: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("✗ Inno Setup failed:")
        print(result.stderr)
        return False
    
    installer_dir = Path("dist/installer")
    if installer_dir.exists():
        installers = list(installer_dir.glob("ANVIL-Setup-*.exe"))
        if installers:
            print(f"✓ Installer created: {installers[0]}")
            return True
    
    print("✗ Installer not found")
    return False

def main():
    """Main build process"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║        ANVIL Windows Installer Build Script          ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    # Check requirements
    if not check_requirements():
        print("\n✗ Build aborted: Missing requirements")
        return 1
    
    # Clean previous builds
    clean_build()
    
    # Build executable
    if not build_executable():
        print("\n✗ Build failed: Executable creation failed")
        return 1
    
    # Build installer
    if not build_installer():
        print("\n✗ Build failed: Installer creation failed")
        return 1
    
    print_step(5, "Build Complete!")
    print("""
    ✓ ANVIL Windows installer has been created successfully!
    
    Next steps:
    1. Test the installer on a clean Windows machine
    2. The installer is located in: dist/installer/
    3. Distribute ANVIL-Setup-*.exe to users
    
    Users can now:
    - Double-click the installer to install ANVIL
    - ANVIL will be available in the Start Menu
    - Settings are stored in their home directory (~/.anvil/)
    """)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
