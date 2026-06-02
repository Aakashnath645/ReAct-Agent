import sys
import io
import os
from pathlib import Path

os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich import box

from src.config import AgentConfig
from src.agent import ReActAgent, AgentStep, AgentResult
from src.reflection import ReflectionEngine
from src.memory import ShortTermMemory, LongTermMemory, EpisodicMemory
from tools.registry import ToolRegistry
from tools.calculator import Calculator
from tools.web_search import WebSearch
from tools.wikipedia import Wikipedia
from tools.file_reader import FileReader
from tools.python_executor import PythonExecutor

console = Console(force_terminal=True)


def display_banner():
    title_art = [
        " ____       _        _    ",
        "|  _ \\ ___ / \\   ___| |_  ",
        "| |_) / _ / _ \\ / __| __| ",
        "|  _ |  _/ ___ | (__| |_  ",
        "|_| \\_\\__/_/   \\_\\___|\\__| ",
    ]

    banner_lines = []
    banner_lines.append("")
    for line in title_art:
        banner_lines.append(f"[bold cyan]{line}[/bold cyan]")
    banner_lines.append("")
    banner_lines.append("[bold white]Reasoning + Acting -- From Scratch[/bold white]")
    banner_lines.append("[dim]No frameworks. Pure Python. Full control.[/dim]")
    banner_lines.append("")
    banner_lines.append("[yellow]Tools:[/yellow]  WebSearch | Calculator | Wikipedia | FileReader | PythonExecutor")
    banner_lines.append("")
    banner_lines.append("[dim]Commands:[/dim]  [green]quit[/green] exit  |  [green]usage[/green] token stats  |  [green]memory[/green] memory stats  |  [green]clear[/green] reset")
    banner_lines.append("")

    console.print(
        Panel(
            "\n".join(banner_lines),
            border_style="bright_blue",
            box=box.DOUBLE,
            padding=(0, 2),
        )
    )


def create_agent() -> tuple[ReActAgent, ReflectionEngine, EpisodicMemory, LongTermMemory]:
    config = AgentConfig()
    config.validate()

    registry = ToolRegistry()
    registry.register(Calculator())
    registry.register(WebSearch())
    registry.register(Wikipedia())
    registry.register(FileReader())
    registry.register(PythonExecutor(timeout=config.sandbox_timeout))

    agent = ReActAgent(tool_registry=registry, config=config)
    reflection_engine = ReflectionEngine(config=config, llm=agent.llm)
    episodic_memory = EpisodicMemory(
        storage_path=str(Path(config.chroma_persist_dir).parent / "episodic_memory.json")
    )
    long_term_memory = LongTermMemory(config=config)

    return agent, reflection_engine, episodic_memory, long_term_memory


def display_step(step: AgentStep):
    if step.is_final:
        console.print(
            Panel(
                Markdown(step.final_answer),
                title="[ANSWER] Final Answer",
                border_style="green",
                box=box.ROUNDED,
            )
        )
        return

    console.print(
        Panel(
            step.thought,
            title=f"[THOUGHT] Step {step.step_number}",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )

    if step.action:
        console.print(
            Panel(
                f"[bold]{step.action}[/bold]\n\nInput: {step.action_input}",
                title="[ACTION]",
                border_style="yellow",
                box=box.ROUNDED,
            )
        )

    if step.observation:
        obs_display = step.observation[:800]
        if len(step.observation) > 800:
            obs_display += "\n\n[dim]... (truncated)[/dim]"
        console.print(
            Panel(
                obs_display,
                title="[OBSERVATION]",
                border_style="magenta",
                box=box.ROUNDED,
            )
        )


def display_usage(result: AgentResult):
    table = Table(title="Usage Statistics", box=box.SIMPLE)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Total Steps", str(result.total_steps))
    table.add_row("API Calls", str(result.usage.get("total_calls", 0)))
    table.add_row("Input Tokens", str(result.usage.get("total_input_tokens", 0)))
    table.add_row("Output Tokens", str(result.usage.get("total_output_tokens", 0)))
    table.add_row("Total Tokens", str(result.usage.get("total_tokens", 0)))
    console.print(table)


def main():
    display_banner()

    try:
        agent, reflection_engine, episodic_memory, long_term_memory = create_agent()
    except ValueError as e:
        console.print(f"\n[bold red]Setup Error:[/bold red] {e}")
        console.print(
            "\n[yellow]To fix:[/yellow]\n"
            "1. Copy .env.example to .env\n"
            "2. Add your Gemini API key from https://ai.google.dev/\n"
        )
        return

    console.print("[green]Agent initialized successfully![/green]")
    console.print(
        f"[dim]Tools: {', '.join(agent.tools.get_tool_names())}[/dim]\n"
    )

    while True:
        try:
            query = console.input("[bold blue]You:[/bold blue] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]Goodbye![/yellow]")
            break

        if not query:
            continue

        if query.lower() in ("quit", "exit", "q"):
            console.print("[yellow]Goodbye![/yellow]")
            break

        if query.lower() == "usage":
            usage = agent.llm.get_usage_summary()
            console.print(f"API Calls: {usage['total_calls']}, Total Tokens: {usage['total_tokens']}")
            continue

        if query.lower() == "memory":
            console.print(f"Episodic memories: {episodic_memory.count}")
            console.print(f"Long-term memories: {long_term_memory.count}")
            continue

        if query.lower() == "clear":
            agent = create_agent()[0]
            console.print("[green]Agent reset.[/green]")
            continue

        console.print()
        console.rule("[bold]Agent Reasoning[/bold]")
        console.print()

        result = agent.run(query, on_step=display_step)

        if not any(s.is_final for s in result.steps):
            console.print(
                Panel(
                    Markdown(result.answer),
                    title="[ANSWER] Best Available Answer",
                    border_style="yellow",
                    box=box.ROUNDED,
                )
            )

        display_usage(result)

        try:
            trajectory = agent.get_trajectory_text(result)

            summary = reflection_engine.summarize_for_memory(result, trajectory)
            long_term_memory.store(summary, metadata={"query": query})

            reflection = reflection_engine.reflect(result, trajectory)
            episodic_memory.add_episode(
                query=query,
                answer=result.answer[:300],
                steps=result.total_steps,
                reflection=reflection,
            )

            console.print(
                Panel(
                    reflection,
                    title="[REFLECTION] Self-Reflection",
                    border_style="blue",
                    box=box.ROUNDED,
                )
            )
        except Exception as e:
            console.print(f"[dim]Reflection skipped: {e}[/dim]")

        console.print()


if __name__ == "__main__":
    main()
