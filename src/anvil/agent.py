from __future__ import annotations
import json
import pathlib
import typer
from rich import print
from .llm import LLM
from .indexer import CodeIndex
from .patcher import Patcher
from .tools.test_tools import run_pytest

app = typer.Typer()

SYS_PLAN = (
    "You are ANVIL, a local code refiner. You examine a repo, infer intent, propose precise diffs,\n"
    "and validate via tests. You return ONLY unified diffs when modifying code."
)

PATCH_PROMPT = (
    "Given the following project context and failing test log, propose a minimal unified diff patch.\n"
    "Rules:\n- Use exact file paths relative to repo root\n- Use unified diff format starting with '---' and '+++'\n- No commentary outside the diff\n"
)

@app.command()
def index(repo: str = typer.Option(..., "--repo")):
    idx = CodeIndex(repo)
    print("[yellow]Building index...[/yellow]")
    idx.build()
    cache = pathlib.Path(repo)/".anvil/index.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"built": True}), encoding='utf-8')
    print(f"[green]Index built successfully. Indexed {idx.index.ntotal} chunks.[/green]")

@app.command()
def auto(repo: str = typer.Option(..., "--repo"), objective: str = typer.Option(..., "--objective")):
    llm = LLM()
    print("[yellow]Building code index...[/yellow]")
    idx = CodeIndex(repo)
    idx.build()
    print(f"[green]Indexed {idx.index.ntotal} chunks[/green]")
    
    print(f"[yellow]Searching for relevant context: {objective}[/yellow]")
    ctx = idx.search(objective, k=12)
    context_blocks = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in ctx])
    
    print("[yellow]Running tests...[/yellow]")
    code, out, err = run_pytest(repo)
    failing = out + "\n" + err
    
    messages = [
        {"role":"system", "content": SYS_PLAN},
        {"role":"user", "content": f"OBJECTIVE: {objective}\n\nCONTEXT:\n{context_blocks}\n\nTEST LOG:\n{failing}\n\n{PATCH_PROMPT}"}
    ]
    
    print("[yellow]Generating patch...[/yellow]")
    diff = llm.complete(messages, max_tokens=1200)
    print(f"[cyan]Generated diff:[/cyan]\n{diff}")
    
    patcher = Patcher(repo)
    commit = patcher.apply_unified_diff(diff)
    print(f"[cyan]Applied patch commit:[/cyan] {commit}")
    
    print("[yellow]Re-running tests...[/yellow]")
    code2, out2, err2 = run_pytest(repo)
    print(out2)
    if code2 != 0:
        print("[red]Tests still failing. Iterate again or open chat.[/red]")
    else:
        print("[green]All tests pass.[/green]")

if __name__ == "__main__":
    app()
