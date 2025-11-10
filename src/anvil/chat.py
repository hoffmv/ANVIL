from __future__ import annotations
import typer
from rich.console import Console
from .llm import LLM
from .indexer import CodeIndex

app = typer.Typer()
console = Console()

@app.callback(invoke_without_command=True)
def main(repo: str = typer.Option(..., "--repo")):
    console.print("[yellow]Building code index...[/yellow]")
    idx = CodeIndex(repo)
    idx.build()
    console.print(f"[green]Indexed {idx.index.ntotal} chunks[/green]")
    
    llm = LLM()
    console.print("[bold green]ANVIL chat ready. Type your request. Ctrl+C to exit.[/bold green]")
    
    while True:
        try:
            q = input("you> ")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Exiting chat.[/yellow]")
            break
        
        if not q.strip():
            continue
            
        ctx = idx.search(q, k=10)
        context_blocks = "\n\n".join([f"# {rel}:{cid}\n{ch}" for (rel,cid,ch,_) in ctx])
        
        messages = [
            {"role":"system","content":"You are ANVIL, a local code refiner."},
            {"role":"user","content": f"Question: {q}\n\nContext:\n{context_blocks}"}
        ]
        
        ans = llm.complete(messages, max_tokens=900)
        console.print(f"[cyan]{ans}[/cyan]\n")

if __name__ == "__main__":
    app()
