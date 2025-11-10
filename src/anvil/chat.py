from __future__ import annotations
import typer
from rich.console import Console
from rich.panel import Panel
from .llm import LLM
from .indexer import CodeIndex
from .tools.registry import RepositoryAnalyzer
from .tools.run_tools import run_many, format_results_summary

app = typer.Typer()
console = Console()

REVIEW_PROMPT = (
    "Analyze the provided codebase context and identify potential issues, code smells, or improvements.\n"
    "Focus on:\n"
    "- Code quality and maintainability\n"
    "- Potential bugs or logic errors\n"
    "- Performance improvements\n"
    "- Security concerns\n"
    "- Best practices violations\n\n"
    "Provide a structured analysis WITHOUT generating diffs. Just list findings and suggestions."
)

@app.callback(invoke_without_command=True)
def main(repo: str = typer.Option(..., "--repo")):
    console.print(Panel.fit(
        "[bold cyan]ANVIL - Local Code Refiner[/bold cyan]\n"
        "[dim]Type your objective or use /review for static analysis[/dim]",
        border_style="cyan"
    ))
    
    analyzer = RepositoryAnalyzer(repo)
    analyzer.detect_repo_capabilities()
    
    summary = analyzer.get_capabilities_summary()
    console.print(f"\n{summary}\n")
    
    console.print("[yellow]Building code index...[/yellow]")
    idx = CodeIndex(repo)
    idx.build()
    console.print(f"[green]Indexed {idx.index.ntotal} chunks[/green]\n")
    
    llm = LLM()
    console.print("[bold green]Chat ready. Commands: /review, /quit, Ctrl+C to exit[/bold green]\n")
    
    while True:
        try:
            q = input("you> ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Exiting chat.[/yellow]")
            break
        
        if not q:
            continue
        
        if q.lower() in ["/quit", "/exit"]:
            console.print("[yellow]Exiting chat.[/yellow]")
            break
        
        if q.lower() == "/review":
            console.print("[yellow]Running static analysis review...[/yellow]\n")
            
            lint_cmds = analyzer.lint_commands()
            if lint_cmds:
                console.print("[yellow]Running available linters...[/yellow]")
                results = run_many(lint_cmds, cwd=repo)
                summary_text = format_results_summary(results)
                console.print(summary_text)
                
                failures = "\n".join([
                    f"{r.command}\n{r.stderr[:500]}" 
                    for r in results if not r.success
                ])
            else:
                failures = "No linters available in this repository."
            
            console.print("\n[yellow]Analyzing codebase for issues...[/yellow]")
            ctx = idx.search("code quality issues bugs improvements", k=15)
            context_blocks = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in ctx])
            
            messages = [
                {"role":"system","content":"You are ANVIL, a code quality expert."},
                {"role":"user","content": f"{REVIEW_PROMPT}\n\nLINTER RESULTS:\n{failures}\n\nCODE CONTEXT:\n{context_blocks}"}
            ]
            
            analysis = llm.complete(messages, max_tokens=1500)
            console.print(Panel(analysis, title="[bold cyan]Code Review Findings[/bold cyan]", border_style="cyan"))
            console.print()
            continue
        
        ctx = idx.search(q, k=10)
        context_blocks = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in ctx])
        
        messages = [
            {"role":"system","content":"You are ANVIL, a local code refiner. When asked to make changes, output ONLY a unified diff with no additional commentary."},
            {"role":"user","content": f"User request: {q}\n\nContext:\n{context_blocks}"}
        ]
        
        ans = llm.complete(messages, max_tokens=1200)
        
        if "---" in ans and "+++" in ans:
            console.print("[cyan]Generated patch:[/cyan]")
            console.print(Panel(ans, border_style="green"))
            console.print("[dim]Use agent.py to apply this patch automatically[/dim]\n")
        else:
            console.print(f"[cyan]ANVIL:[/cyan] {ans}\n")

if __name__ == "__main__":
    app()
