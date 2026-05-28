"""Terminal UI for BranchTale using rich."""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.markdown import Markdown
from rich.rule import Rule
from rich.prompt import Prompt, IntPrompt

console = Console()


def print_title():
    """Print the game title screen."""
    console.print()
    title = Text()
    title.append("  Branch", style="bold cyan")
    title.append("Tale", style="bold magenta")
    console.print(Panel(title, border_style="cyan", padding=(1, 2)))
    console.print()
    console.print(
        "  [dim]A terminal interactive fiction game powered by AI[/dim]\n"
    )


def print_genres(genres: dict) -> str:
    """Print genre selection and return the selected key."""
    console.print(Panel("Choose your story genre", border_style="magenta"))
    console.print()
    for key, genre in genres.items():
        console.print(f"  [cyan]{key}[/cyan]. {genre['name']}")
    console.print()

    while True:
        choice = Prompt.ask(
            "Select a genre", choices=list(genres.keys()), default="1"
        )
        if choice in genres:
            return choice
        console.print("[red]Invalid choice. Try again.[/red]")


def print_character_name() -> str:
    """Ask for character name."""
    console.print()
    console.print(Panel("Create your character", border_style="magenta"))
    console.print()
    name = Prompt.ask("Enter your character name", default="无名者")
    return name


def print_story(text: str):
    """Render story text."""
    console.print()
    console.print(Rule("📖  Story", style="cyan"))
    console.print()
    console.print(Markdown(text))
    console.print()


def print_choices(choices: list[str]) -> int:
    """Display choices and return selected index."""
    console.print(Rule("⚔️  What do you do?", style="yellow"))
    console.print()
    for i, choice in enumerate(choices, 1):
        console.print(f"  [cyan]{i}[/cyan]. {choice}")
    console.print()

    while True:
        choice = IntPrompt.ask("Your choice", default=1)
        if 1 <= choice <= len(choices):
            return choice
        console.print(f"[red]Enter a number between 1 and {len(choices)}.[/red]")


def print_custom_action() -> str | None:
    """Offer custom action input. Returns the action or None."""
    action = Prompt.ask(
        "Or type your own action (or press Enter to skip)", default=""
    )
    return action.strip() if action.strip() else None


def print_game_over(won: bool = True):
    """Print game over screen."""
    console.print()
    if won:
        style = "bold green"
        msg = "✨ The End — A story well lived ✨"
    else:
        style = "bold red"
        msg = "💀 The End — Your story fades into darkness 💀"
    console.print(Panel(msg, border_style="cyan", padding=(1, 3)))
    console.print()


def print_loading():
    """Show a 'generating' message."""
    console.print()
    console.print("  [dim]✨ The storyteller is weaving your tale...[/dim]\n")


def print_turn_counter(turn: int):
    """Print current turn number."""
    console.print(f"  [dim]Turn {turn}[/dim]")


def print_error(msg: str):
    """Print an error message."""
    console.print(f"\n  [red]{msg}[/red]\n")


def print_retry_error(msg: str, attempt: int, max_retries: int):
    """Print retry message."""
    console.print(
        f"  [dim]Attempt {attempt}/{max_retries}: {msg}[/dim]\n"
    )
