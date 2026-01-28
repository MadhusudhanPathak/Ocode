# Ollama Code CLI - To Do List

## Phase 1: Project Setup and Structure
- [ ] Create proper Python package structure with src layout
- [ ] Set up setup.py or pyproject.toml for pip installation
- [ ] Define package name as `ollama-code-cli` with entry point `ollama-code` (alias: `ocode`)
- [ ] Set Python version requirement to 3.8+
- [ ] Create __init__.py and __version__.py files
- [ ] Organize modules: config management, chat interface, file operations, git integration, history management, model handling
- [ ] Create requirements.txt with dependencies: ollama, click/typer, rich, pygments, gitpython, prompt_toolkit

## Phase 2: Configuration System
- [ ] Create configuration directory: `~/.ollama-code/`
- [ ] Create config file: `~/.ollama-code/config.json`
- [ ] Implement first-run setup prompting user to select default model and set preferences
- [ ] Define config schema with default_model, theme, auto_save_sessions, confirm_shell_commands, confirm_file_modifications

## Phase 3: Core Interactive Chat Interface
- [ ] Implement Rich-based terminal UI with panel showing current model, session ID, timestamp
- [ ] Add syntax-highlighted code blocks in responses
- [ ] Create command prompt format: `[model-name] >>>`
- [ ] Implement multi-line input support
- [ ] Add streaming response display with typing effect
- [ ] Implement special commands: /help, /model, /exit, /quit, /save, /clear, /read, /files, /exec, /git

## Phase 4: File Operations & Context Management
- [ ] Implement reading single or multiple files into conversation context
- [ ] Support glob patterns for file selection
- [ ] Display file tree when loading directories
- [ ] Track which files are in current context
- [ ] Implement file modification capabilities with confirmation and backup
- [ ] Show file paths in chat when referencing code

## Phase 5: Coding Assistance Features
- [ ] Implement natural language handlers for code generation
- [ ] Implement code explanation with file context
- [ ] Add refactoring capabilities
- [ ] Add debugging analysis
- [ ] Implement code review functionality
- [ ] Add documentation generation (docstrings)
- [ ] Add project analysis
- [ ] Implement code search functionality

## Phase 6: Model Management
- [ ] Query Ollama API for available models using ollama.list()
- [ ] Display formatted table of models with name, size, modified date
- [ ] Create interactive model selection menu
- [ ] Allow model switching with /model command during session
- [ ] Validate model availability before switching

## Phase 7: Session History & Persistence
- [ ] Create history directory: `~/.ollama-code/history/`
- [ ] Save each session as JSON file with timestamp
- [ ] Define session data structure with messages, files, commands, etc.
- [ ] Implement history commands: --history, --load, export functionality

## Phase 8: Local.md Change Log File
- [ ] Auto-create `local.md` in project root directory
- [ ] Update after each session with summary in markdown format
- [ ] Include model used, duration, summary, files modified, commands executed, key changes

## Phase 9: Git Integration
- [ ] Implement git status functionality
- [ ] Implement git diff with syntax highlighting
- [ ] Add git log functionality
- [ ] Create git commit suggestions
- [ ] Detect if directory is a git repository
- [ ] Add warnings for dirty working directories

## Phase 10: Shell Command Execution
- [ ] Parse requests for shell commands
- [ ] Display command preview in highlighted box
- [ ] Require explicit confirmation before execution
- [ ] Capture and display command output
- [ ] Log executed commands in session history and local.md

## Phase 11: CLI Command Interface
- [ ] Implement top-level command: ocode (interactive session)
- [ ] Add --model option to start with specific model
- [ ] Implement --list-models functionality
- [ ] Add --history functionality
- [ ] Implement --load functionality
- [ ] Add --query for one-shot queries
- [ ] Add --version and --help

## Phase 12: Error Handling & Validation
- [ ] Check if Ollama is running (API connectivity test)
- [ ] Handle missing models gracefully
- [ ] Handle file not found errors
- [ ] Implement network timeout handling
- [ ] Handle keyboard interrupts
- [ ] Validate file paths before operations
- [ ] Confirm destructive operations

## Phase 13: User Experience Enhancements
- [ ] Create welcome banner with ASCII art and version info
- [ ] Add loading spinners for API calls
- [ ] Implement progress bars for multi-file operations
- [ ] Add color-coded message types
- [ ] Implement auto-complete for file paths
- [ ] Add command history navigation
- [ ] Implement graceful shutdown with session save prompt

## Phase 14: Documentation
- [ ] Create comprehensive README.md with project description
- [ ] Add installation instructions
- [ ] Include quick start guide with examples
- [ ] Document configuration options
- [ ] Create command reference table
- [ ] Add usage examples for each feature
- [ ] Include troubleshooting section
- [ ] Add contributing guidelines
- [ ] Add license information

## Phase 15: Additional Files
- [ ] Create .gitignore with Python standard ignores
- [ ] Create LICENSE file (MIT)
- [ ] Create CHANGELOG.md
- [ ] Set up tests/ directory with basic unit tests
- [ ] Create example configurations in examples/

## Phase 16: Code Quality
- [ ] Follow PEP 8 style guidelines
- [ ] Add type hints for all functions
- [ ] Add docstrings for all public methods (Google style)
- [ ] Ensure modular, reusable code structure
- [ ] Implement exception handling throughout
- [ ] Add logging for debugging
- [ ] Remove hardcoded values (use constants)