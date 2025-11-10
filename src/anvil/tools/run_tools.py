from __future__ import annotations
import subprocess
import platform
from typing import Optional, List, Tuple
from dataclasses import dataclass

@dataclass
class CommandResult:
    command: str
    exit_code: int
    stdout: str
    stderr: str
    success: bool

def run(cmd: str, cwd: Optional[str] = None, timeout: int = 300) -> CommandResult:
    try:
        popen_kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.PIPE,
            'text': True,
            'cwd': cwd,
            'shell': True
        }
        
        if platform.system() != 'Windows':
            popen_kwargs['executable'] = '/bin/bash'
        
        p = subprocess.Popen(cmd, **popen_kwargs)
        out, err = p.communicate(timeout=timeout)
        return CommandResult(
            command=cmd,
            exit_code=p.returncode,
            stdout=out,
            stderr=err,
            success=p.returncode == 0
        )
    except subprocess.TimeoutExpired:
        p.kill()
        return CommandResult(
            command=cmd,
            exit_code=-1,
            stdout="",
            stderr=f"Command timed out after {timeout}s",
            success=False
        )
    except Exception as e:
        return CommandResult(
            command=cmd,
            exit_code=-1,
            stdout="",
            stderr=str(e),
            success=False
        )

def run_many(commands: List[Tuple[str, str]], cwd: Optional[str] = None) -> List[CommandResult]:
    results = []
    for lang, cmd in commands:
        result = run(cmd, cwd=cwd)
        result.command = f"[{lang}] {cmd}"
        results.append(result)
    return results

def format_results_summary(results: List[CommandResult]) -> str:
    if not results:
        return "No commands executed"
    
    lines = []
    passed = sum(1 for r in results if r.success)
    failed = len(results) - passed
    
    lines.append(f"\n{'='*60}")
    lines.append(f"Command Summary: {passed} passed, {failed} failed")
    lines.append(f"{'='*60}\n")
    
    for result in results:
        status = "✓" if result.success else "✗"
        lines.append(f"{status} {result.command}")
        if not result.success:
            if result.stderr:
                lines.append(f"  Error: {result.stderr[:200]}")
    
    return "\n".join(lines)
