"""Configuration management for Ollama Code CLI."""

import json
import os
from pathlib import Path
from typing import Dict, Any

from rich.console import Console
from rich.prompt import Prompt, Confirm

console = Console()

DEFAULT_CONFIG = {
    "default_model": "",
    "theme": "monokai",
    "auto_save_sessions": True,
    "confirm_shell_commands": True,
    "confirm_file_modifications": True,
    "autonomy_level": "ask",  # Default autonomy level
    "usage_tracking": {
        "enabled": True,
        "stats": {}
    }
}


class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / ".ollama-code"
        self.config_file = self.config_dir / "config.json"
        self.ensure_config_exists()
    
    def ensure_config_exists(self):
        """Ensure the config directory and file exist."""
        self.config_dir.mkdir(exist_ok=True)

        if not self.config_file.exists():
            console.print("[bold yellow]Configuration file not found. Creating default configuration...[/bold yellow]")

            try:
                import ollama
                response = ollama.list()
                models = response.models if hasattr(response, 'models') else []

                if models:
                    model_names = [getattr(model, 'model', 'Unknown') for model in models]
                    console.print("\n[bold]Available Ollama Models:[/bold]")
                    for i, model_name in enumerate(model_names, 1):
                        console.print(f"{i}. {model_name}")

                    choice = Prompt.ask("\nSelect a default model (enter number or name)", default="1")

                    try:
                        index = int(choice) - 1
                        if 0 <= index < len(model_names):
                            DEFAULT_CONFIG["default_model"] = model_names[index]
                        else:
                            console.print("[yellow]Invalid selection.[/yellow]")
                    except ValueError:
                        DEFAULT_CONFIG["default_model"] = choice if choice in model_names else DEFAULT_CONFIG["default_model"]
                else:
                    console.print("[yellow]No models found.[/yellow]")
            except Exception as e:
                console.print(f"[red]Error connecting to Ollama: {e}[/red]")

            # Configure preferences
            DEFAULT_CONFIG.update({
                "theme": Prompt.ask("Select theme", default=DEFAULT_CONFIG["theme"],
                                  choices=["monokai", "github-dark", "one-dark", "dracula", "native"]),
                "auto_save_sessions": Confirm.ask("Enable auto-save sessions?", default=DEFAULT_CONFIG["auto_save_sessions"]),
                "confirm_shell_commands": Confirm.ask("Confirm shell commands before execution?", default=DEFAULT_CONFIG["confirm_shell_commands"]),
                "confirm_file_modifications": Confirm.ask("Confirm file modifications before applying?", default=DEFAULT_CONFIG["confirm_file_modifications"])
            })

            with open(self.config_file, 'w') as f:
                json.dump(DEFAULT_CONFIG, f, indent=2)
            console.print(f"[green]Configuration saved to {self.config_file}[/green]")
    
    def get_config(self) -> Dict[str, Any]:
        """Get the current configuration."""
        with open(self.config_file, 'r') as f:
            return json.load(f)

    def update_config(self, updates: Dict[str, Any]):
        """Update the configuration with new values."""
        config = self.get_config()
        config.update(updates)

        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)

    def update_usage_stats(self, model_name: str, tokens_used: int = 0, session_duration: int = 0):
        """Update usage statistics for a model."""
        config = self.get_config()

        if "usage_tracking" not in config:
            config["usage_tracking"] = {"enabled": True, "stats": {}}

        if "stats" not in config["usage_tracking"]:
            config["usage_tracking"]["stats"] = {}

        stats = config["usage_tracking"]["stats"]

        if model_name not in stats:
            stats[model_name] = {
                "sessions_count": 0,
                "total_tokens_used": 0,
                "total_duration_seconds": 0,
                "last_used": ""
            }

        from datetime import datetime
        stats[model_name]["sessions_count"] += 1
        stats[model_name]["total_tokens_used"] += tokens_used
        stats[model_name]["total_duration_seconds"] += session_duration
        stats[model_name]["last_used"] = datetime.now().isoformat()

        # Update the config file
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)

    def get_usage_stats(self):
        """Get current usage statistics, filtered to only include available models."""
        import ollama
        config = self.get_config()
        all_stats = config.get("usage_tracking", {}).get("stats", {})

        # Get the list of currently available models
        try:
            response = ollama.list()
            available_models = {getattr(model, 'model', 'Unknown') for model in response.models}
        except:
            # If we can't get the model list, return all stats
            return all_stats

        # Filter stats to only include available models
        filtered_stats = {model: stats for model, stats in all_stats.items() if model in available_models}
        return filtered_stats

    def get_preferred_model(self) -> str:
        """Get the preferred model based on usage statistics."""
        config = self.get_config()
        usage_stats = config.get("usage_tracking", {}).get("stats", {})

        if not usage_stats:
            return None

        # Find most recently used model
        latest_used_model = max(usage_stats.keys(),
                               key=lambda m: usage_stats[m].get("last_used", ""))
        return latest_used_model if usage_stats[latest_used_model].get("last_used") else None

    def set_last_used_model(self, model_name: str):
        """Set the last used model in the config."""
        config = self.get_config()
        config["default_model"] = model_name
        self.update_config(config)

    def get_autonomy_level(self) -> str:
        """Get the current autonomy level."""
        config = self.get_config()
        return config.get("autonomy_level", "ask")

    def set_autonomy_level(self, level: str):
        """Set the autonomy level in the config."""
        valid_levels = ["plan", "ask", "auto-edit", "yolo"]
        if level not in valid_levels:
            raise ValueError(f"Invalid autonomy level. Valid options: {valid_levels}")

        config = self.get_config()
        config["autonomy_level"] = level
        self.update_config(config)