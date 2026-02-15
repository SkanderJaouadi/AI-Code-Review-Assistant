import os
from typing import TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END

# Pretty UI Imports
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()

# --- 🔑 CONFIGURATION ---
GEMMA_KEY = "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" 
LLAMA_KEY = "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"

def create_agent_model(model_name: str, api_key: str):
    return ChatOpenAI(
        model=model_name,
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        default_headers={"HTTP-Referer": "http://localhost:3000", "X-Title": "Concise Reviewer"}
    )

gemma_3 = create_agent_model("google/gemma-3-27b-it:free", GEMMA_KEY)
llama_3 = create_agent_model("meta-llama/llama-3.3-70b-instruct:free", LLAMA_KEY)

# --- 🧠 STATE DEFINITION ---
class ReviewState(TypedDict):
    code: str
    explanation: str
    bugs: str
    suggestions: str

# --- 🤖 AGENT NODES (SIMPLIFIED PROMPTS) ---

def reader_node(state: ReviewState):
    console.print(Panel("[bold cyan]Agent 1: Code Reader[/bold cyan]", border_style="cyan"))
    # Constraint: One short sentence only.
    prompt = f"In one short sentence, what does this code do? No intro:\n{state['code']}"
    res = gemma_3.invoke([HumanMessage(content=prompt)])
    return {"explanation": res.content}

def bug_finder_node(state: ReviewState):
    console.print(Panel("[bold magenta]Agent 2: Bug Finder[/bold magenta]", border_style="magenta"))
    # Constraint: Raw list of errors only.
    prompt = f"List only the technical bugs in this code. No conversation, just bullets:\n{state['code']}"
    res = llama_3.invoke([HumanMessage(content=prompt)])
    return {"bugs": res.content}

def suggestion_node(state: ReviewState):
    console.print(Panel("[bold yellow]Agent 3: Suggestion Agent[/bold yellow]", border_style="yellow"))
    # Constraint: Direct improvements only.
    prompt = f"Based on these bugs: {state['bugs']}, provide exactly 3 brief tips to improve this code. No fluff."
    res = gemma_3.invoke([HumanMessage(content=prompt)])
    return {"suggestions": res.content}

# --- 🕸️ GRAPH ASSEMBLY ---
workflow = StateGraph(ReviewState)
workflow.add_node("reader", reader_node)
workflow.add_node("bug_finder", bug_finder_node)
workflow.add_node("suggester", suggestion_node)
workflow.set_entry_point("reader")
workflow.add_edge("reader", "bug_finder")
workflow.add_edge("bug_finder", "suggester")
workflow.add_edge("suggester", END)
app = workflow.compile()

# --- 🚀 INTERACTIVE LOOP ---
DEFAULT_CODE = """def hello_world()
    msg = "Hello" + name
    print(msg)
    return msg"""

if __name__ == "__main__":
    console.print(Panel.fit("[bold green]🐍 CONCISE AI REVIEWER[/bold green]", subtitle="Quiet Mode Active"))

    while True:
        console.print("\n[bold white]Paste code + Enter x2 (or Enter x2 for Default, 'exit' to quit):[/bold white]")
        
        lines = []
        while True:
            line = input()
            if line.lower() == "exit":
                exit()
            if line == "":
                break
            lines.append(line)
        
        user_code = "\n".join(lines).strip()
        
        if not user_code:
            user_code = DEFAULT_CODE
            console.print("[dim]Running default script...[/dim]")

        try:
            with console.status("[bold green]Working..."):
                final_report = app.invoke({"code": user_code})
            
            console.print("\n" + "━" * 60)
            console.print(Panel(Markdown(f"**Goal:** {final_report['explanation']}"), border_style="cyan"))
            console.print(Panel(Markdown(f"**Bugs:**\n{final_report['bugs']}"), border_style="magenta"))
            console.print(Panel(Markdown(f"**Tips:**\n{final_report['suggestions']}"), border_style="yellow"))
            console.print("━" * 60 + "\n")
            
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")