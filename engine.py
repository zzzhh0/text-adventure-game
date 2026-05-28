"""Game engine — manages state and the main game loop."""

import asyncio
import sys
from branchtale.config import GENRES, MAX_HISTORY_TURNS, MAX_TURNS
from branchtale.llm import build_messages, call_llm
from branchtale.ui import (
    console,
    print_character_name,
    print_choices,
    print_custom_action,
    print_error,
    print_game_over,
    print_genres,
    print_loading,
    print_story,
    print_title,
    print_turn_counter,
    print_retry_error,
)


def _safe(text: str) -> str:
    """Strip surrogate characters that break encoding."""
    return text.encode("utf-8", errors="replace").decode("utf-8")


class GameState:
    """Tracks the current state of a game session."""

    def __init__(self):
        self.genre: str = ""
        self.character_name: str = ""
        self.history: list[dict] = []
        self.turn: int = 0
        self.is_ending: bool = False


def setup_game() -> GameState:
    """Run the setup flow and return a GameState."""
    print_title()

    # Genre selection
    genre_key = print_genres(GENRES)
    genre = GENRES[genre_key]["name"]

    # Character name
    character_name = _safe(print_character_name())

    console.print()
    console.print(f"  [dim]Genre: {genre}[/dim]")
    console.print(f"  [dim]Character: {character_name}[/dim]\n")

    state = GameState()
    state.genre = GENRES[genre_key]["prompt"]
    state.character_name = character_name
    return state


async def play_turn(state: GameState, custom_action: str | None = None) -> bool:
    """Execute one turn. Returns True if game should continue."""
    state.turn += 1
    print_turn_counter(state.turn)

    # Build conversation messages
    messages = build_messages(
        genre=state.genre,
        character_name=state.character_name,
        history=state.history[-MAX_HISTORY_TURNS:],
        custom_action=custom_action,
    )

    # Call LLM
    print_loading()
    try:
        result = await call_llm(messages)
    except RuntimeError as e:
        print_error(str(e))
        return False

    # Display story
    print_story(result["story"])

    # Save to history
    state.history.append(
        {
            "response": result["story"] + "\n\nChoices:\n"
            + "\n".join(f"{i+1}. {c}" for i, c in enumerate(result["choices"])),
            "choices": result["choices"],
        }
    )

    # Check for ending
    if result["is_ending"] or state.turn >= MAX_TURNS:
        print_game_over(won=True)
        return False

    # Present choices
    selected = print_choices(result["choices"])
    chosen_text = result["choices"][selected - 1]

    # Optionally allow custom action
    custom = print_custom_action()
    if custom:
        custom = _safe(custom)
    state.history[-1]["choice"] = custom if custom else chosen_text

    return True


async def run_game():
    """Main entry point."""
    state = setup_game()

    running = True
    custom_action: str | None = None

    while running:
        try:
            running = await play_turn(state, custom_action)
            custom_action = None
        except KeyboardInterrupt:
            console.print()
            console.print("  [dim]Thanks for playing BranchTale![/dim]\n")
            break


def main():
    """CLI entry point."""
    try:
        asyncio.run(run_game())
    except KeyboardInterrupt:
        console.print()
        console.print("  [dim]Thanks for playing BranchTale![/dim]\n")
