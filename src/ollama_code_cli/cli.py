"""Main CLI module for Ollama Code CLI."""

import sys
import click
from rich.console import Console
from rich.table import Table

from .__version__ import __version__
from .config_manager import ConfigManager
from .chat_interface import ChatInterface
from .model_manager import ModelManager

console = Console()

@click.command()
@click.option('--model', '-m', default=None, help='Specify the model to use')
@click.option('--list-models', is_flag=True, help='List available Ollama models')
@click.option('--history', is_flag=True, help='Show session history')
@click.option('--load', default=None, help='Load a previous session by ID')
@click.option('--query', default=None, help='One-shot query without interactive mode')
@click.option('--file', default=None, multiple=True, help='Files to include in context for one-shot query')
@click.option('--version', is_flag=True, help='Show version information')
@click.option('--usage-stats', is_flag=True, help='Show usage statistics')
def main(model, list_models, history, load, query, file, version, usage_stats):
    """Ollama Code CLI - Interact with Ollama models for coding tasks."""

    if version:
        console.print(f"Ollama Code CLI v{__version__}")
        return

    if list_models:
        ModelManager().list_models()
        return

    if usage_stats:
        config_manager = ConfigManager()
        stats = config_manager.get_usage_stats()

        if not stats:
            console.print("[yellow]No usage statistics available yet.[/yellow]")
            return

        table = Table(title="Usage Statistics")
        table.add_column("Model", style="cyan", no_wrap=True)
        table.add_column("Sessions", style="magenta")
        table.add_column("Tokens Used", style="green")
        table.add_column("Duration (sec)", style="blue")
        table.add_column("Last Used", style="yellow")

        for model_name, stat in stats.items():
            table.add_row(
                model_name,
                str(stat.get("sessions_count", 0)),
                str(stat.get("total_tokens_used", 0)),
                str(stat.get("total_duration_seconds", 0)),
                stat.get("last_used", "")[:19]  # Shorten ISO datetime
            )

        console.print(table)
        return

    if history:
        console.print("Session history feature coming soon...")
        return

    if load:
        console.print(f"Loading session {load} feature coming soon...")
        return

    if query:
        console.print("One-shot query mode coming soon...")
        return

    # Start interactive chat session
    config_manager = ConfigManager()
    config = config_manager.get_config()

    if model:
        config['default_model'] = model
    elif not config.get('default_model'):
        preferred_model = config_manager.get_preferred_model()
        if preferred_model:
            config['default_model'] = preferred_model

    ChatInterface(config).start_interactive_session()


if __name__ == "__main__":
    main()