# Ollama Code CLI - Agent Information

## Project Overview
Ollama Code CLI is a powerful command-line interface for interacting with Ollama models for coding tasks. It provides an interactive chat interface with advanced features for code generation, analysis, and execution.

## Key Features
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

## Architecture
The application follows a modular design with clear separation of concerns:

### Core Modules
- `src/ollama_code_cli/cli.py` - Main CLI entry point and command parsing
- `src/ollama_code_cli/config_manager.py` - Configuration management and user preferences
- `src/ollama_code_cli/chat_interface.py` - Interactive chat interface with Rich UI
- `src/ollama_code_cli/model_manager.py` - Ollama model interactions and listing
- `src/ollama_code_cli/file_operations.py` - File reading/writing operations
- `src/ollama_code_cli/git_integration.py` - Git functionality integration
- `src/ollama_code_cli/session_manager.py` - Session persistence and management
- `src/ollama_code_cli/changelog_manager.py` - Project changelog management

### Key Classes and Functions
- `ConfigManager` - Handles configuration file creation and management
- `ChatInterface` - Main interactive chat functionality
- `ModelManager` - Interacts with Ollama API
- `FileManager` - Handles file operations
- `GitManager` - Git operations wrapper

## Autonomy Levels
The application implements four autonomy levels:
- `plan`: Analyze only, do not modify files or execute commands
- `ask`: Require approval for file edits or shell commands (default)
- `auto-edit`: Automatically approve file edits
- `yolo`: Automatically approve all tools

## Command Structure
### CLI Commands
- `ocode` or `ollama-code` - Start interactive session
- `--model` or `-m` - Specify model to use
- `--list-models` - List available Ollama models
- `--history` - Show session history
- `--load` - Load a previous session
- `--query` - One-shot query mode
- `--file` - Include files in context for queries
- `--version` - Show version information
- `--usage-stats` - Show usage statistics

### Interactive Commands
- `/help` - Show available commands
- `/model [name]` - Switch to a different model
- `/approval [level]` - Set autonomy level
- `/exit` or `/quit` - End the session
- `/save` - Manually save the current session
- `/clear` - Clear the screen
- `/read <filepath>` - Load a file into context
- `/files` - Show files in current context
- `/exec <command>` - Execute a shell command
- `/git <action>` - Git operations
- `/usage` - Show usage statistics

## Configuration
The application creates a configuration file at `~/.ollama-code/config.json` with the following structure:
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

## Dependencies
- `ollama` - Ollama API client
- `click` - CLI framework
- `rich` - Terminal formatting and syntax highlighting
- `pygments` - Code syntax highlighting
- `GitPython` - Git operations
- `prompt_toolkit` - Interactive prompts

## File Structure
```
ollama-code-cli/
├── src/
│   └── ollama_code_cli/
│       ├── __init__.py
│       ├── __version__.py
│       ├── cli.py
│       ├── config_manager.py
│       ├── chat_interface.py
│       ├── model_manager.py
│       ├── file_operations.py
│       ├── git_integration.py
│       ├── session_manager.py
│       └── changelog_manager.py
├── tests/
├── examples/
├── README.md
├── CHANGELOG.md
├── LICENSE
├── requirements.txt
├── setup.py
└── pyproject.toml
```

## Current State
- All features implemented and working
- Autonomy levels fully integrated
- Usage statistics tracking operational
- Code execution with safety checks implemented
- Cross-platform compatibility maintained
- Configuration persistence working
- Session management functional

## Resume Points
- Continue development on remaining features if any
- Add more comprehensive tests
- Enhance documentation
- Consider adding more programming language support for code execution
- Improve error handling and user feedback
- Add more Git operations support
- Enhance the changelog generation format