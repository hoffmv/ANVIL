from __future__ import annotations
import subprocess
import shlex
from typing import Optional

def run(cmd: str, cwd: Optional[str] = None) -> tuple[int,str,str]:
    p = subprocess.Popen(shlex.split(cmd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
    out, err = p.communicate()
    return p.returncode, out, err

def run_pytest(repo: Optional[str] = None) -> tuple[int,str,str]:
    return run('pytest -q', cwd=repo)
