# Ollama Code CLI

A powerful command-line interface for interacting with Ollama models for coding tasks.

## Features

- Interactive chat interface with syntax highlighting
- File operations (read, write, context management)
- Git integration (status, diff, commit)
- Shell command execution with confirmation
- Session history and persistence
- Model management and switching
- Configuration system with customizable themes
- Local changelog generation (local.md)
- Code execution capabilities (Python, JavaScript, Bash)
- Autonomy levels for automation control
- Usage statistics tracking

## Installation

### Prerequisites

- Python 3.8+
- Ollama (https://ollama.ai/)
- Git (for git integration features)

### Install from Source

```bash
git clone https://github.com/yourusername/ollama-code-cli.git
cd ollama-code-cli
pip install -e .
```

### Install via pip

```bash
pip install ollama-code-cli
```

## Quick Start

After installation, run the CLI for the first time to set up your configuration:

```bash
ocode
```

Or use the alternative command:

```bash
ollama-code
```

## Usage

### Interactive Mode

Start an interactive session with the default model:

```bash
ocode
```

### Specify a Model

Start with a specific model:

```bash
ocode --model codellama:7b
ocode -m deepseek-coder:latest
```

### List Available Models

View all available Ollama models:

```bash
ocode --list-models
```

### View Usage Statistics

View your usage statistics to see which models you use most:

```bash
ocode --usage-stats
```

### View Session History

List all previous sessions:

```bash
ocode --history
```

### One-Shot Queries

Run a single query without entering interactive mode:

```bash
ocode --query "Explain this function" --file script.py
```

## Configuration

On first run, the CLI will create a configuration file at `~/.ollama-code/config.json` with the following defaults:

```json
{
  "default_model": "",
  "theme": "monokai",
  "auto_save_sessions": true,
  "confirm_shell_commands": true,
  "confirm_file_modifications": true,
  "autonomy_level": "ask",
  "usage_tracking": {
    "enabled": true,
    "stats": {}
  }
}
```

## Interactive Commands

While in the interactive session, you can use these special commands:

- `/help` - Show available commands
- `/model [name]` - Switch to a different model
- `/approval [level]` - Set autonomy level (interactive if no level provided)
- `/exit` or `/quit` - End the session
- `/save` - Manually save the current session
- `/clear` - Clear the screen
- `/read <filepath>` - Load a file into context
- `/files` - Show files in current context
- `/exec <command>` - Execute a shell command (with confirmation)
- `/git <action>` - Perform git operations (status, diff, commit)
- `/usage` - Show usage statistics

## Autonomy Levels

- `plan`: Analyze only, do not modify files or execute commands
- `ask`: Require approval for file edits or shell commands (default)
- `auto-edit`: Automatically approve file edits
- `yolo`: Automatically approve all tools

## Examples

### Code Generation
```
[default_model] >>> Create a Python function that calculates factorial
```

### Code Explanation
```
[default_model] >>> Explain this code:
/read math_utils.py
```

### Git Operations
```
[default_model] >>> /git status
[default_model] >>> /git diff
[default_model] >>> /git commit "Add new feature"
```

### File Operations
```
[default_model] >>> /read src/main.py
[default_model] >>> Modify this function to handle edge cases
```

### Set Autonomy Level
```
[default_model] >>> /approval auto-edit
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Troubleshooting

### Ollama Not Found
Make sure Ollama is installed and running. Visit https://ollama.ai/ for installation instructions.

### Model Not Found
Pull the required model first: `ollama pull codellama:latest`

### Permission Errors
Ensure you have write permissions to the `~/.ollama-code/` directory.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.