from __future__ import annotations
import json
import pathlib
import typer
from rich import print
from rich.console import Console
from rich.table import Table
from .llm import LLM
from .indexer import CodeIndex
from .patcher import Patcher
from .tools.registry import RepositoryAnalyzer
from .tools.run_tools import run_many, format_results_summary

app = typer.Typer()
console = Console()

SYS_PLAN = (
    "You are ANVIL, a local code refiner. You examine a repo, infer intent, propose precise diffs,\n"
    "and validate via tests. You return ONLY unified diffs when modifying code."
)

PATCH_PROMPT = (
    "Given the following project context and validation results, propose a minimal unified diff patch.\n"
    "Rules:\n- Use exact file paths relative to repo root\n- Use unified diff format starting with '---' and '+++'\n- No commentary outside the diff\n"
)

RETRY_PROMPT = (
    "The previous patch was applied but tests/linters still fail. Propose a follow-up unified diff to fix the remaining issues.\n"
    "Rules:\n- Use exact file paths relative to repo root\n- Use unified diff format starting with '---' and '+++'\n- No commentary outside the diff\n"
)

def show_capabilities(analyzer: RepositoryAnalyzer):
    summary = analyzer.get_capabilities_summary()
    console.print(f"\n[bold cyan]{summary}[/bold cyan]\n")

def run_validation(analyzer: RepositoryAnalyzer, repo: str, phase: str = "initial") -> tuple[bool, str]:
    print(f"\n[bold yellow]{'='*60}[/bold yellow]")
    print(f"[bold yellow]{phase.upper()} VALIDATION[/bold yellow]")
    print(f"[bold yellow]{'='*60}[/bold yellow]\n")
    
    all_results = []
    
    lint_cmds = analyzer.lint_commands()
    if lint_cmds:
        print("[yellow]Running linters...[/yellow]")
        results = run_many(lint_cmds, cwd=repo)
        all_results.extend(results)
    
    test_cmds = analyzer.test_commands()
    if test_cmds:
        print("[yellow]Running tests...[/yellow]")
        results = run_many(test_cmds, cwd=repo)
        all_results.extend(results)
    
    build_cmds = analyzer.build_commands()
    if build_cmds:
        print("[yellow]Running builds...[/yellow]")
        results = run_many(build_cmds, cwd=repo)
        all_results.extend(results)
    
    summary = format_results_summary(all_results)
    console.print(summary)
    
    all_passed = all(r.success for r in all_results)
    
    failure_details = ""
    for result in all_results:
        if not result.success:
            failure_details += f"\n{result.command}\nSTDOUT: {result.stdout}\nSTDERR: {result.stderr}\n"
    
    return all_passed, failure_details

@app.command()
def index(repo: str = typer.Option(..., "--repo")):
    print("[bold cyan]ANVIL - Local Code Refiner[/bold cyan]\n")
    
    analyzer = RepositoryAnalyzer(repo)
    analyzer.detect_repo_capabilities()
    show_capabilities(analyzer)
    
    idx = CodeIndex(repo)
    print("[yellow]Building index...[/yellow]")
    idx.build()
    cache = pathlib.Path(repo)/".anvil/index.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"built": True}), encoding='utf-8')
    print(f"[green]Index built successfully. Indexed {idx.index.ntotal} chunks.[/green]")

@app.command()
def auto(repo: str = typer.Option(..., "--repo"), objective: str = typer.Option(..., "--objective")):
    print("[bold cyan]ANVIL - Local Code Refiner[/bold cyan]\n")
    
    analyzer = RepositoryAnalyzer(repo)
    analyzer.detect_repo_capabilities()
    show_capabilities(analyzer)
    
    llm = LLM()
    print("[yellow]Building code index...[/yellow]")
    idx = CodeIndex(repo)
    idx.build()
    print(f"[green]Indexed {idx.index.ntotal} chunks[/green]\n")
    
    print(f"[cyan]Objective: {objective}[/cyan]")
    print(f"[yellow]Searching for relevant context...[/yellow]")
    ctx = idx.search(objective, k=12)
    context_blocks = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in ctx])
    
    print("[yellow]Running initial validation...[/yellow]")
    initial_pass, initial_failures = run_validation(analyzer, repo, "initial")
    
    messages = [
        {"role":"system", "content": SYS_PLAN},
        {"role":"user", "content": f"OBJECTIVE: {objective}\n\nCONTEXT:\n{context_blocks}\n\nVALIDATION RESULTS:\n{initial_failures}\n\n{PATCH_PROMPT}"}
    ]
    
    print("\n[yellow]Generating patch...[/yellow]")
    diff = llm.complete(messages, max_tokens=1200)
    print(f"\n[cyan]Generated patch:[/cyan]\n{diff}\n")
    
    patcher = Patcher(repo)
    try:
        commit = patcher.apply_unified_diff(diff)
        print(f"[green]✓ Applied patch commit: {commit}[/green]\n")
    except Exception as e:
        print(f"[red]✗ Failed to apply patch: {e}[/red]")
        return
    
    print("[yellow]Running post-patch validation...[/yellow]")
    post_pass, post_failures = run_validation(analyzer, repo, "post-patch")
    
    if not post_pass:
        print("\n[yellow]Validation failures detected. Attempting one retry...[/yellow]")
        
        retry_ctx = idx.search(objective, k=8)
        retry_context = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in retry_ctx])
        
        retry_messages = [
            {"role":"system", "content": SYS_PLAN},
            {"role":"user", "content": f"OBJECTIVE: {objective}\n\nCONTEXT:\n{retry_context}\n\nFAILURES:\n{post_failures}\n\n{RETRY_PROMPT}"}
        ]
        
        retry_diff = llm.complete(retry_messages, max_tokens=1200)
        print(f"\n[cyan]Generated retry patch:[/cyan]\n{retry_diff}\n")
        
        try:
            retry_commit = patcher.apply_unified_diff(retry_diff)
            print(f"[green]✓ Applied retry patch commit: {retry_commit}[/green]\n")
        except Exception as e:
            print(f"[red]✗ Failed to apply retry patch: {e}[/red]")
            return
        
        print("[yellow]Running final validation...[/yellow]")
        final_pass, final_failures = run_validation(analyzer, repo, "final")
        
        if final_pass:
            print("\n[bold green]{'='*60}[/bold green]")
            print("[bold green]SUCCESS: All validations passed after retry![/bold green]")
            print("[bold green]{'='*60}[/bold green]")
        else:
            print("\n[bold red]{'='*60}[/bold red]")
            print("[bold red]Some validations still failing. Manual review needed.[/bold red]")
            print("[bold red]{'='*60}[/bold red]")
    else:
        print("\n[bold green]{'='*60}[/bold green]")
        print("[bold green]SUCCESS: All validations passed![/bold green]")
        print("[bold green]{'='*60}[/bold green]")
    
    changed_files_count = len(diff.split('---')[1:]) if '---' in diff else 0
    print(f"\n[cyan]Summary:[/cyan]")
    print(f"  • Changed files: ~{changed_files_count}")
    print(f"  • Languages detected: {len(analyzer.detected_languages)}")
    print(f"  • Linters run: {len(analyzer.lint_commands())}")
    print(f"  • Tests run: {len(analyzer.test_commands())}")
    print(f"  • Builds run: {len(analyzer.build_commands())}")

if __name__ == "__main__":
    app()
