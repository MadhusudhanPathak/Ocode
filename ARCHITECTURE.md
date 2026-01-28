# Ollama Code CLI - Project Structure

## Overview
Ollama Code CLI is a powerful command-line interface for interacting with Ollama models for coding tasks.

## Directory Structure
```
ollama-code-cli/
├── src/
│   └── ollama_code_cli/
│       ├── __init__.py
│       ├── __version__.py
│       ├── cli.py              # Main CLI entry point
│       ├── config_manager.py   # Configuration management
│       ├── chat_interface.py   # Interactive chat interface
│       ├── model_manager.py    # Model management
│       ├── file_operations.py  # File operations
│       ├── git_integration.py  # Git integration
│       ├── session_manager.py  # Session management
│       └── changelog_manager.py # Changelog management
├── tests/
│   └── test_basic.py          # Basic tests
├── examples/
│   └── config_example.json    # Example configuration
├── .gitignore
├── .gitattributes
├── README.md
├── CHANGELOG.md
├── LICENSE
├── COPYING
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── requirements.txt
├── setup.py
├── pyproject.toml
└── To_Do.md
```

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
- `cli.py`: Handles command-line interface and argument parsing
- `config_manager.py`: Manages configuration and user preferences
- `chat_interface.py`: Implements the interactive chat interface
- `model_manager.py`: Handles Ollama model interactions
- `file_operations.py`: Manages file reading/writing operations
- `git_integration.py`: Provides Git functionality
- `session_manager.py`: Handles session persistence
- `changelog_manager.py`: Manages project changelog

## Installation
See README.md for installation instructions.

## Contributing
See CONTRIBUTING.md for contribution guidelines.