"""Model management for Ollama Code CLI."""

import ollama
from rich.console import Console
from rich.table import Table
from datetime import datetime

console = Console()


class ModelManager:
    def __init__(self):
        pass
    
    def list_models(self):
        """List all available Ollama models."""
        try:
            response = ollama.list()
            # The response is now an object with a 'models' attribute containing Model objects
            models = response.models if hasattr(response, 'models') else []

            if not models:
                console.print("[yellow]No models found. Please pull some models with 'ollama pull'.[/yellow]")
                return

            table = Table(title="Available Ollama Models")
            table.add_column("Name", style="cyan", no_wrap=True)
            table.add_column("Size", style="magenta")
            table.add_column("Modified", style="green")

            for model in models:
                # Access attributes directly from the Model object
                name = getattr(model, 'model', 'Unknown')
                size = self.format_file_size(getattr(model, 'size', 0))
                modified_obj = getattr(model, 'modified_at', None)

                # Format the datetime object
                modified_str = ''
                if modified_obj:
                    try:
                        # Convert datetime object to string
                        modified_str = modified_obj.strftime("%Y-%m-%d %H:%M")
                    except:
                        modified_str = str(modified_obj)

                table.add_row(name, size, modified_str)

            console.print(table)
        except Exception as e:
            console.print(f"[red]Error listing models: {e}[/red]")
    
    def format_file_size(self, size_bytes) -> str:
        """Format file size in human-readable format."""
        try:
            size_bytes = int(size_bytes)
        except (ValueError, TypeError):
            return "Unknown"

        if size_bytes == 0:
            return "0B"

        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024.0 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1

        return f"{size_bytes:.1f}{size_names[i]}"
    
    def validate_model(self, model_name: str) -> bool:
        """Validate if a model exists."""
        try:
            response = ollama.list()
            # The response is now an object with a 'models' attribute containing Model objects
            models = response.models if hasattr(response, 'models') else []
            model_names = [getattr(model, 'model', '') for model in models]
            return model_name in model_names
        except Exception:
            return False