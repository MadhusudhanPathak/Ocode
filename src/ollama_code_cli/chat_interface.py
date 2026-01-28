"""Interactive chat interface for Ollama Code CLI."""

import os
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
from prompt_toolkit import prompt
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import WordCompleter

from .file_operations import FileManager
from .git_integration import GitManager
from .session_manager import SessionManager
from .config_manager import ConfigManager


class ChatInterface:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.console = Console()
        self.file_manager = FileManager()
        self.git_manager = GitManager()
        self.session_manager = SessionManager()
        self.config_manager = ConfigManager()
        self.current_session = None

        # Use preferred model based on usage statistics
        preferred_model = self.config_manager.get_preferred_model()

        if preferred_model is None:
            # No usage history, ask user to select a model
            self.model = self._select_model_interactively()
        else:
            self.model = preferred_model

        # Get autonomy level
        self.autonomy_level = self.config_manager.get_autonomy_level()

        self.context_files = []
        self.messages = []
        self.session_start_time = None  # Track session start time for usage stats

        # Create history file path
        self.history_file = Path.home() / ".ollama-code" / "chat_history.log"

    def _select_model_interactively(self) -> str:
        """Interactively ask user to select a model when no history exists."""
        from .model_manager import ModelManager
        model_manager = ModelManager()

        try:
            response = ollama.list()
            models = response.models if hasattr(response, 'models') else []

            if not models:
                self.console.print("[yellow]No models found. Please pull some models with 'ollama pull'.[/yellow]")
                return "codellama:latest"  # fallback

            # Create a list of model names for selection
            model_names = [getattr(model, 'model', 'Unknown') for model in models]

            if len(model_names) == 0:
                self.console.print("[yellow]No models found. Please pull some models with 'ollama pull'.[/yellow]")
                return "codellama:latest"  # fallback

            # Display numbered list of models
            self.console.print("\n[bold]Available Models:[/bold]")
            for i, model_name in enumerate(model_names, 1):
                self.console.print(f"{i}. {model_name}")

            # Get user selection
            try:
                selection = Prompt.ask(
                    "\nEnter the number of the model you want to use",
                    choices=[str(i) for i in range(1, len(model_names) + 1)],
                    show_choices=False
                )
                selected_index = int(selection) - 1
                selected_model = model_names[selected_index]

                # Update the config with the selected model as the default
                self.config_manager.set_last_used_model(selected_model)

                return selected_model
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Model selection cancelled. Please try again.[/yellow]")
                # Force user to select a model
                return self._select_model_interactively()

        except Exception as e:
            self.console.print(f"[red]Error getting models: {e}[/red]")
            # Force user to select a model
            return self._select_model_interactively()
        
    def start_interactive_session(self):
        """Start the interactive chat session."""
        self._display_welcome_banner()

        # Track session start time for usage statistics
        self.session_start_time = datetime.now()

        # Create new session
        self.current_session = self.session_manager.create_new_session(self.model)

        # Main chat loop
        while True:
            try:
                # Display header
                self._display_header()

                # Get user input
                user_input = self._get_user_input()

                if not user_input:
                    continue

                # Process special commands
                if user_input.startswith('/'):
                    if self._process_special_command(user_input):
                        continue  # Skip processing as regular message
                else:
                    # Add user message to context
                    self.messages.append({"role": "user", "content": user_input})

                    # Display user message
                    self.console.print(Panel(
                        Syntax(user_input, "markdown", theme=self.config.get("theme", "monokai")),
                        title="You",
                        border_style="blue"
                    ))

                # Get response from Ollama
                response_content, tokens_used = self._get_ollama_response()

                if response_content:
                    # Display response
                    self._display_assistant_response(response_content)

                    # Add assistant response to context
                    self.messages.append({"role": "assistant", "content": response_content})

                    # Update session with new messages
                    self.session_manager.update_session_messages(
                        self.current_session['session_id'],
                        self.messages
                    )

            except KeyboardInterrupt:
                self._handle_keyboard_interrupt()
                break
            except EOFError:
                self._handle_exit()
                break
    
    def _display_welcome_banner(self):
        """Display the welcome banner."""
        banner = r"""
  ___  _    ____ ____    _  _____  _    ____ _____ 
 / _ \| |  / ___|  _ \  | |/ / _ \| |  / ___| ____|
| | | | | | |   | |_) | | ' / | | | | | |   |  _|  
| |_| | |__| |___|  _ <  | . \ |_| | |__| |___| |___ 
 \__\_\_____\____|_| \_\ |_|\_\___/|_____\____|_____|
                                                     
        """
        self.console.print(banner, style="bold green")
        self.console.print(f"[bold]Welcome to Ollama Code CLI v0.1.0![/bold]")
        self.console.print(f"[italic]Using model: {self.model}[/italic]\n")
    
    def _display_header(self):
        """Display the session header."""
        header_text = (
            f"Model: {self.model} | "
            f"Session: {self.current_session['session_id'][:8]} | "
            f"Time: {datetime.now().strftime('%H:%M:%S')} | "
            f"Files: {len(self.context_files)}"
        )
        self.console.print(Panel(header_text, title="Ollama Code CLI", style="bold blue"))
    
    def _get_user_input(self) -> str:
        """Get input from the user."""
        try:
            # Create completer for special commands
            special_commands = [
                '/help', '/model', '/exit', '/quit', '/save', '/clear',
                '/read', '/files', '/exec', '/git', '/usage'
            ]
            completer = WordCompleter(special_commands, ignore_case=True)

            # Get input with history and auto-suggestion
            user_input = prompt(
                f"[{self.model}] >>> ",
                history=FileHistory(str(self.history_file)),
                auto_suggest=AutoSuggestFromHistory(),
                completer=completer,
                complete_while_typing=True
            )
        except Exception:
            # Fallback to basic input if prompt_toolkit fails
            user_input = input(f"[{self.model}] >>> ")

        return user_input.strip()
    
    def _process_special_command(self, command: str) -> bool:
        """Process special commands that start with /."""
        command_parts = command.split(' ', 1)
        cmd = command_parts[0].lower()
        
        if cmd == '/help':
            self._show_help()
        elif cmd == '/model':
            self._switch_model(command_parts[1] if len(command_parts) > 1 else None)
        elif cmd in ['/exit', '/quit']:
            self._handle_exit()
            return True
        elif cmd == '/save':
            self._save_session()
        elif cmd == '/clear':
            self._clear_screen()
        elif cmd == '/read':
            if len(command_parts) > 1:
                self._read_file(command_parts[1])
            else:
                self.console.print("[red]Usage: /read <filepath>[/red]")
        elif cmd == '/files':
            self._list_context_files()
        elif cmd == '/exec':
            if len(command_parts) > 1:
                self._execute_shell_command(command_parts[1])
            else:
                self.console.print("[red]Usage: /exec <command>[/red]")
        elif cmd == '/git':
            if len(command_parts) > 1:
                self._git_operation(command_parts[1])
            else:
                self.console.print("[red]Usage: /git <action>[/red]")
        elif cmd == '/usage':
            self._show_usage_stats()
        elif cmd == '/approval':
            self._process_approval_command(command_parts[1] if len(command_parts) > 1 else None)
        else:
            self.console.print(f"[red]Unknown command: {cmd}. Type /help for available commands.[/red]")

        return True  # Command processed, skip regular message handling
    
    def _show_help(self):
        """Show help information."""
        help_text = """
[b]Available Commands:[/b]
/help - Show this help message
/model [name] - Switch to a different model (interactive if no name provided)
/approval [level] - Set autonomy level (interactive if no level provided)
/exit or /quit - Exit the session
/save - Manually save the current session
/clear - Clear the screen
/read <filepath> - Load a file into context
/files - Show files in current context
/exec <command> - Execute a shell command (with confirmation)
/git <action> - Perform git operations (status, diff, commit, etc.)
/usage - Show usage statistics

[b]Autonomy Levels:[/b]
- plan: Analyze only, do not modify files or execute commands
- ask: Require approval for file edits or shell commands (default)
- auto-edit: Automatically approve file edits
- yolo: Automatically approve all tools

[b]General Usage:[/b]
Simply type your coding questions or requests, and the AI will assist you.
You can refer to loaded files in your prompts using their filenames.
        """
        self.console.print(Panel(help_text, title="Help", border_style="green"))

    def _process_approval_command(self, level: str = None):
        """Process the approval command to set autonomy level."""
        if not level:
            # Show available autonomy levels and let user select
            levels = [
                ("plan", "Analyze only, do not modify files or execute commands"),
                ("ask", "Require approval for file edits or shell commands (default)"),
                ("auto-edit", "Automatically approve file edits"),
                ("yolo", "Automatically approve all tools")
            ]

            self.console.print("\n[bold]Autonomy Levels:[/bold]")
            for i, (level_name, description) in enumerate(levels, 1):
                self.console.print(f"{i}. {level_name} - {description}")

            # Get user selection
            try:
                selection = Prompt.ask(
                    f"\nSelect autonomy level (1-{len(levels)})",
                    choices=[str(i) for i in range(1, len(levels) + 1)],
                    show_choices=False
                )
                selected_index = int(selection) - 1
                selected_level = levels[selected_index][0]

                # Update the autonomy level
                self.config_manager.set_autonomy_level(selected_level)
                self.autonomy_level = selected_level

                self.console.print(f"[green]Autonomy level set to '{selected_level}'[/green]")
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Autonomy level selection cancelled.[/yellow]")
        else:
            # Validate and set the provided level
            valid_levels = ["plan", "ask", "auto-edit", "yolo"]
            if level not in valid_levels:
                self.console.print(f"[red]Invalid autonomy level. Valid options: {', '.join(valid_levels)}[/red]")
                return

            self.config_manager.set_autonomy_level(level)
            self.autonomy_level = level
            self.console.print(f"[green]Autonomy level set to '{level}'[/green]")

    def _show_usage_stats(self):
        """Show usage statistics."""
        stats = self.config_manager.get_usage_stats()

        if not stats:
            self.console.print("[yellow]No usage statistics available yet.[/yellow]")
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

        self.console.print(table)
    
    def _switch_model(self, model_name: Optional[str]):
        """Switch to a different model."""
        if not model_name:
            # Show available models and let user select by number
            from .model_manager import ModelManager
            model_manager = ModelManager()

            try:
                response = ollama.list()
                models = response.models if hasattr(response, 'models') else []

                if not models:
                    self.console.print("[yellow]No models found. Please pull some models with 'ollama pull'.[/yellow]")
                    return

                # Create a list of model names for selection
                model_names = [getattr(model, 'model', 'Unknown') for model in models]

                if len(model_names) == 0:
                    self.console.print("[yellow]No models found. Please pull some models with 'ollama pull'.[/yellow]")
                    return

                # Display numbered list of models
                self.console.print("\n[bold]Available Models:[/bold]")
                for i, model_name in enumerate(model_names, 1):
                    self.console.print(f"{i}. {model_name}")

                # Get user selection
                try:
                    selection = Prompt.ask(
                        "\nEnter the number of the model you want to use",
                        choices=[str(i) for i in range(1, len(model_names) + 1)],
                        show_choices=False
                    )
                    selected_index = int(selection) - 1
                    selected_model = model_names[selected_index]
                    self._apply_model_change(selected_model)
                except KeyboardInterrupt:
                    self.console.print("\n[yellow]Model selection cancelled.[/yellow]")

            except Exception as e:
                self.console.print(f"[red]Error getting models: {e}[/red]")
                # Fallback to listing models
                model_manager.list_models()
                # Then ask user to select a model
                selected_model = self._select_model_interactively()
                self._apply_model_change(selected_model)
            return

        # Validate model exists
        from .model_manager import ModelManager
        model_manager = ModelManager()
        if model_manager.validate_model(model_name):
            self._apply_model_change(model_name)
        else:
            self.console.print(f"[red]Model '{model_name}' not found. Use /list-models to see available models.[/red]")

    def _apply_model_change(self, new_model: str):
        """Apply the model change and update configuration."""
        old_model = self.model
        self.model = new_model
        self.config["default_model"] = new_model

        # Update config
        from .config_manager import ConfigManager
        config_manager = ConfigManager()
        config_manager.update_config({"default_model": new_model})
        config_manager.set_last_used_model(new_model)

        self.console.print(f"[green]Switched from '{old_model}' to '{new_model}'[/green]")
    
    def _save_session(self):
        """Manually save the current session."""
        try:
            self.session_manager.save_session(self.current_session['session_id'], self.messages, self.context_files)
            self.console.print("[green]Session saved successfully![/green]")
        except Exception as e:
            self.console.print(f"[red]Error saving session: {e}[/red]")
    
    def _read_file(self, filepath: str):
        """Read a file into the context."""
        try:
            content = self.file_manager.read_file(filepath)
            self.context_files.append(filepath)
            
            # Add file content to messages context
            file_msg = f"Content of {filepath}:\n```\n{content}\n```"
            self.messages.append({"role": "user", "content": file_msg})
            
            self.console.print(f"[green]Loaded file: {filepath}[/green]")
            self.console.print(Panel(
                Syntax(content, "python", line_numbers=True),
                title=f"Contents of {filepath}",
                border_style="green"
            ))
        except Exception as e:
            self.console.print(f"[red]Error reading file {filepath}: {e}[/red]")
    
    def _clear_screen(self):
        """Clear the screen in a cross-platform way."""
        import os
        import sys

        # Try Rich's clear method first
        try:
            self.console.clear()
            # Also print a few blank lines to ensure clearing in some terminals
            print('\n' * 50)  # Extra blank lines for terminals that don't clear
        except:
            # Fallback to OS-specific clearing
            try:
                os.system('cls' if os.name == 'nt' else 'clear')
            except:
                # If all else fails, just print blank lines
                print('\n' * 50)

    def _list_context_files(self):
        """List files currently in context."""
        if not self.context_files:
            self.console.print("[yellow]No files in current context.[/yellow]")
        else:
            self.console.print("[bold]Files in current context:[/bold]")
            for i, filepath in enumerate(self.context_files, 1):
                self.console.print(f"{i}. {filepath}")
    
    def _execute_shell_command(self, command: str):
        """Execute a shell command with confirmation based on autonomy level."""
        # Check autonomy level
        if self.autonomy_level == "plan":
            self.console.print("[yellow]Plan mode: Would execute shell command (but not actually executing):[/yellow]")
            self.console.print(f"[yellow]$ {command}[/yellow]")
            return
        elif self.autonomy_level in ["ask", "auto-edit"]:
            # Ask for confirmation for ask and auto-edit modes (auto-edit still asks for shell commands)
            if self.config.get("confirm_shell_commands", True):
                confirm = Confirm.ask(f"[yellow]Execute shell command: {command}?[/yellow]")
                if not confirm:
                    self.console.print("[red]Command cancelled.[/red]")
                    return
        # For "yolo" mode, execute without confirmation

        try:
            import subprocess
            result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=os.getcwd())

            self.console.print(Panel(f"$ {command}\n\n{result.stdout}", title="Command Output", border_style="blue"))

            if result.stderr:
                self.console.print(Panel(result.stderr, title="Errors", border_style="red"))

            # Log command in session
            self.current_session.setdefault('commands_executed', []).append(command)

        except Exception as e:
            self.console.print(f"[red]Error executing command: {e}[/red]")
    
    def _git_operation(self, action: str):
        """Perform git operations."""
        try:
            if action.lower() == 'status':
                status = self.git_manager.status()
                self.console.print(Panel(status, title="Git Status", border_style="blue"))
            elif action.lower() == 'diff':
                diff = self.git_manager.diff()
                self.console.print(Panel(
                    Syntax(diff, "diff"),
                    title="Git Diff",
                    border_style="yellow"
                ))
            elif action.lower().startswith('commit'):
                # Check autonomy level for commit operation
                if self.autonomy_level == "plan":
                    self.console.print("[yellow]Plan mode: Would commit changes (but not actually executing):[/yellow]")
                    self.console.print(f"[yellow]Commit message: {action.split(' ', 1)[1] if ' ' in action else ''}[/yellow]")
                    return

                # For other autonomy levels, proceed with confirmation as needed
                if self.autonomy_level in ["ask", "auto-edit"]:
                    confirm = Confirm.ask("[yellow]Proceed with git commit?[/yellow]")
                    if not confirm:
                        self.console.print("[red]Git commit cancelled.[/red]")
                        return

                # Extract commit message if provided
                parts = action.split(' ', 1)
                if len(parts) > 1:
                    message = parts[1]
                    result = self.git_manager.commit(message)
                    self.console.print(f"[green]{result}[/green]")
                else:
                    self.console.print("[red]Usage: /git commit \"commit message\"[/red]")
            else:
                self.console.print(f"[red]Unsupported git action: {action}. Supported: status, diff, commit[/red]")
        except Exception as e:
            self.console.print(f"[red]Git operation failed: {e}[/red]")

    def _should_allow_file_modification(self) -> bool:
        """Check if file modification should be allowed based on autonomy level."""
        if self.autonomy_level == "plan":
            return False
        elif self.autonomy_level == "ask":
            return Confirm.ask("[yellow]Allow file modification?[/yellow]")
        elif self.autonomy_level == "auto-edit":
            return True
        elif self.autonomy_level == "yolo":
            return True
        return False  # Default to safe behavior
    
    def _get_ollama_response(self) -> str:
        """Get response from Ollama API."""
        try:
            # Show loading indicator
            with self.console.status("[bold green]Thinking...", spinner="dots"):
                response = ollama.chat(
                    model=self.model,
                    messages=self.messages,
                    stream=False
                )

                # Extract the response content
                content = response['message']['content']

                # Extract token usage if available
                total_tokens = 0
                if 'eval_count' in response:
                    total_tokens = response['eval_count']
                elif 'prompt_eval_count' in response:
                    total_tokens = response['prompt_eval_count']

                return content, total_tokens
        except Exception as e:
            self.console.print(f"[red]Error getting response from Ollama: {e}[/red]")
            return "", 0
    
    def _display_assistant_response(self, response: str):
        """Display the assistant's response with proper formatting."""
        # Check if response contains code blocks
        if '```' in response:
            # Split the response into parts
            parts = response.split('```')
            for i, part in enumerate(parts):
                if i % 2 == 0:  # Regular text
                    if part.strip():
                        self.console.print(Panel(part, title="Assistant", border_style="green"))
                else:  # Code block
                    # Determine language if specified
                    lines = part.split('\n', 1)
                    if len(lines) > 1:
                        lang_line = lines[0].strip()
                        if lang_line and lang_line in ['python', 'javascript', 'java', 'cpp', 'c', 'go', 'rust', 'ts', 'typescript', 'bash', 'sh', 'json', 'yaml', 'html', 'css']:
                            # First line is language identifier
                            language = lang_line
                            code_content = lines[1] if len(lines) > 1 else ''
                        else:
                            # First line is not a recognized language, treat as code
                            code_content = part
                            language = 'python'  # default
                    else:
                        # Only one line, treat as code
                        code_content = part
                        language = 'python'  # default

                    # Print the code block
                    self.console.print(Panel(
                        Syntax(code_content, language, theme=self.config.get("theme", "monokai"), line_numbers=True),
                        title=f"Assistant Code ({language})",
                        border_style="green"
                    ))

                    # Ask user if they want to execute the code (if it's executable)
                    if self._is_executable_language(language) and code_content.strip():
                        # Check autonomy level for code execution
                        if self.autonomy_level == "plan":
                            self.console.print(Panel(
                                Syntax(code_content, language, theme=self.config.get("theme", "monokai"), line_numbers=True),
                                title=f"Planned Code Execution ({language}) - Not Executed",
                                border_style="yellow"
                            ))
                            self.console.print("[yellow]Plan mode: Code would be executed but not actually running.[/yellow]")
                        else:
                            execute = False
                            if self.autonomy_level == "ask":
                                if self.config.get("confirm_file_modifications", True):
                                    execute = Confirm.ask(f"[yellow]Execute this {language} code?[/yellow]")
                                else:
                                    execute = True  # Auto-execute if confirmations are disabled
                            elif self.autonomy_level in ["auto-edit", "yolo"]:
                                execute = True  # Auto-execute in these modes

                            if execute:
                                output = self._execute_code(code_content, language)
                                self.console.print(Panel(
                                    output,
                                    title=f"Execution Output ({language})",
                                    border_style="blue"
                                ))

                                # Add execution result to messages
                                exec_result = f"Execution result for {language} code:\n{output}"
                                self.messages.append({"role": "system", "content": exec_result})
        else:
            # Regular text response
            self.console.print(Panel(response, title="Assistant", border_style="green"))

    def _is_executable_language(self, language: str) -> bool:
        """Check if the language is executable."""
        executable_languages = ['python', 'javascript', 'bash', 'sh']
        return language.lower() in executable_languages

    def _execute_code(self, code: str, language: str) -> str:
        """Execute the code and return the output."""
        import subprocess
        import tempfile
        import os

        try:
            # Check if the interpreter exists and prepare command
            if language.lower() in ['python']:
                interpreter = None
                for cmd in ['python', 'python3']:
                    try:
                        subprocess.run([cmd, '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                        interpreter = cmd
                        break
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        continue
                if not interpreter:
                    return "Python interpreter not found. Cannot execute Python code."
                cmd_args = [interpreter]
                suffix = '.py'

            elif language.lower() in ['javascript', 'js']:
                try:
                    subprocess.run(['node', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                except (subprocess.CalledProcessError, FileNotFoundError):
                    return "Node.js not found. Cannot execute JavaScript code."
                cmd_args = ['node']
                suffix = '.js'

            elif language.lower() in ['bash', 'sh']:
                try:
                    subprocess.run(['bash', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                except (subprocess.CalledProcessError, FileNotFoundError):
                    return "Bash not found. Cannot execute bash/shell code."
                cmd_args = ['bash']
                suffix = '.sh'
            else:
                return f"Language {language} is not supported for execution."

            # Create and execute temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False) as f:
                f.write(code)
                temp_filename = f.name

            result = subprocess.run(cmd_args + [temp_filename], capture_output=True, text=True, timeout=30)
            os.unlink(temp_filename)

            # Format output
            output = result.stdout
            if result.stderr:
                output += f"\nSTDERR:\n{result.stderr}"
            if result.returncode != 0:
                output += f"\nReturn code: {result.returncode}"

            return output if output else "Code executed successfully (no output)"

        except subprocess.TimeoutExpired:
            try: os.unlink(temp_filename)
            except: pass
            return "Execution timed out after 30 seconds."
        except Exception as e:
            try: os.unlink(temp_filename)
            except: pass
            return f"Error executing code: {str(e)}"
    
    def _handle_keyboard_interrupt(self):
        """Handle keyboard interrupt (Ctrl+C)."""
        self.console.print("\n[yellow]Received keyboard interrupt.[/yellow]")
        save = Confirm.ask("Save session before exiting?")
        if save:
            self._save_session()
    
    def _handle_exit(self):
        """Handle exit procedure."""
        self.console.print("\n[yellow]Exiting Ollama Code CLI...[/yellow]")

        # Calculate session duration for usage tracking
        session_duration = 0
        if self.session_start_time:
            session_end_time = datetime.now()
            session_duration = (session_end_time - self.session_start_time).total_seconds()

        # Save session if auto_save is enabled
        if self.config.get("auto_save_sessions", True):
            try:
                self.session_manager.save_session(
                    self.current_session['session_id'],
                    self.messages,
                    self.context_files
                )
                self.console.print("[green]Session saved successfully![/green]")
            except Exception as e:
                self.console.print(f"[red]Error saving session: {e}[/red]")

        # Update usage statistics
        try:
            self.config_manager.update_usage_stats(
                model_name=self.model,
                tokens_used=0,  # We could track cumulative tokens if needed
                session_duration=int(session_duration)
            )
        except Exception as e:
            self.console.print(f"[red]Error updating usage stats: {e}[/red]")

        # Update local.md changelog
        try:
            self._update_changelog()
        except Exception as e:
            self.console.print(f"[red]Error updating changelog: {e}[/red]")

        exit(0)
    
    def _update_changelog(self):
        """Update the local.md changelog file."""
        from .changelog_manager import ChangelogManager
        changelog_manager = ChangelogManager()
        
        # Prepare session summary
        duration = datetime.now() - datetime.fromisoformat(self.current_session['start_time'])
        summary = {
            'session_id': self.current_session['session_id'],
            'model': self.model,
            'duration': str(duration),
            'summary': 'Interactive coding session',
            'files_accessed': self.context_files,
            'commands_executed': self.current_session.get('commands_executed', []),
            'files_modified': []  # Would be populated if files were modified
        }
        
        changelog_manager.update_changelog(summary)