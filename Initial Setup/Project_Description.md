**PROJECT SPECIFICATIONS:**

**1\. PROJECT STRUCTURE & PACKAGING**

*   Create a proper Python package structure with src layout
*   Include setup.py or pyproject.toml for pip installation
*   Package name: `ollama-code-cli`
*   Entry point command: `ollama-code` (alias: `ocode`)
*   Python version requirement: 3.8+
*   Include **init**.py, **version**.py, and proper module organization
*   Separate modules for: config management, chat interface, file operations, git integration, history management, and model handling

**2\. DEPENDENCIES** Required libraries (add to requirements.txt and setup configuration):

*   `ollama` - Ollama API client
*   `click` or `typer` - CLI framework
*   `rich` - Terminal formatting and syntax highlighting
*   `pygments` - Code syntax highlighting
*   `gitpython` - Git operations
*   `prompt_toolkit` - Interactive prompts
*   Standard library: `json`, `pathlib`, `datetime`, `os`

**3\. CONFIGURATION SYSTEM**

*   Configuration directory: `~/.ollama-code/`
*   Config file: `~/.ollama-code/config.json`
*   On first run, create config directory and prompt user to:
    *   Select default Ollama model from available models
    *   Set preferences (theme, auto-save, etc.)
*   Config schema:

json

    {
      "default_model": "codellama:latest",
      "theme": "monokai",
      "auto_save_sessions": true,
      "confirm_shell_commands": true,
      "confirm_file_modifications": true
    }

**4\. CORE INTERACTIVE CHAT INTERFACE**

*   Use Rich library for beautiful terminal UI
*   Display panel showing: current model, session ID, timestamp
*   Syntax-highlighted code blocks in responses
*   Command prompt format: `[model-name] >>>`
*   Multi-line input support (use special key combo like Alt+Enter)
*   Streaming response display with typing effect
*   Special commands within chat (prefix with `/`):
    *   `/help` - Show available commands
    *   `/model` - Switch model mid-session
    *   `/exit` or `/quit` - End session
    *   `/save` - Manually save session
    *   `/clear` - Clear screen
    *   `/read <filepath>` - Load file into context
    *   `/files` - Show files in current context
    *   `/exec <command>` - Execute shell command (with confirmation)
    *   `/git <action>` - Git operations (status, diff, commit)

**5\. FILE OPERATIONS & CONTEXT MANAGEMENT**

*   Read single or multiple files into conversation context
*   Support glob patterns (e.g., `*.py`, `src/**/*.js`)
*   Display file tree when loading directories
*   Track which files are in current context
*   File modification capabilities:
    *   Create new files with confirmation
    *   Modify existing files with diff preview
    *   Backup original files before modification
*   Show file paths in chat when referencing code

**6\. CODING ASSISTANCE FEATURES** Implement natural language handlers for:

*   **Code Generation**: "Create a function that..."
*   **Code Explanation**: "Explain this code..." (with file context)
*   **Refactoring**: "Refactor this to use..." (suggest improvements)
*   **Debugging**: "Why is this code failing..." (analyze errors)
*   **Code Review**: "Review this file for best practices"
*   **Documentation**: "Generate docstrings for..." (Google/NumPy/Sphinx formats)
*   **Project Analysis**: Analyze entire project structure and suggest improvements
*   **Code Search**: "Find all functions that use X pattern"

**7\. MODEL MANAGEMENT**

*   On startup, query Ollama API for available models using `ollama.list()`
*   Display formatted table of models with: name, size, modified date
*   Interactive model selection menu (numbered list)
*   Allow model switching with `/model` command during session
*   Validate model availability before switching
*   Display current model prominently in UI header

**8\. SESSION HISTORY & PERSISTENCE**

*   History directory: `~/.ollama-code/history/`
*   Save each session as JSON file: `session_YYYYMMDD_HHMMSS.json`
*   Session data structure:

json

    {
      "session_id": "unique-id",
      "model": "model-name",
      "start_time": "ISO-8601",
      "end_time": "ISO-8601",
      "messages": [
        {"role": "user", "content": "...", "timestamp": "..."},
        {"role": "assistant", "content": "...", "timestamp": "..."}
      ],
      "files_accessed": ["file1.py", "file2.js"],
      "commands_executed": ["git status", "pytest"],
      "files_modified": ["created: new.py", "modified: old.py"]
    }

*   Implement history commands:
    *   `ocode --history` - List all past sessions
    *   `ocode --load <session-id>` - Continue previous session
    *   Export session to markdown or JSON format

**9\. LOCAL.MD CHANGELOG FILE**

*   Auto-create `local.md` in project root directory (where CLI is run)
*   Update after each session with summary
*   Markdown format structure:

markdown

    # Ollama Code CLI - Project Changelog
    
    ## Session: 2024-01-25 14:30:22
    **Model:** codellama:latest
    **Duration:** 15 minutes
    
    ### Summary
    Created new authentication module and refactored user endpoints.
    
    ### Files Modified
    - Created: `src/auth.py` - Authentication middleware
    - Modified: `src/api/users.py` - Updated login endpoint
    - Modified: `tests/test_auth.py` - Added auth tests
    
    ### Commands Executed
    - `pytest tests/test_auth.py`
    - `git add src/auth.py`
    
    ### Key Changes
    - Implemented JWT token authentication
    - Added password hashing with bcrypt
    - Created user session management
    
    ---

**10\. GIT INTEGRATION** Use GitPython to implement:

*   `git status` - Show working directory status
*   `git diff` - Show unstaged changes with syntax highlighting
*   `git log` - Recent commit history
*   `git commit` suggestions - Analyze changes and suggest commit messages
*   Detect if directory is a git repository
*   Warning before making changes in dirty working directory

**11\. SHELL COMMAND EXECUTION**

*   Parse requests like "run tests" or "install package X"
*   Suggest appropriate shell commands
*   Display command preview in highlighted box
*   Require explicit confirmation (y/n prompt) before execution
*   Capture and display command output
*   Log executed commands in session history and local.md

**12\. CLI COMMAND INTERFACE** Implement these top-level commands:

bash

    # Start interactive session with default model
    ocode
    
    # Start with specific model
    ocode --model codellama:latest
    ocode -m deepseek-coder
    
    # List available Ollama models
    ocode --list-models
    
    # View session history
    ocode --history
    
    # Load previous session
    ocode --load <session-id>
    
    # One-shot query (no interactive mode)
    ocode --query "Explain this function" --file script.py
    
    # Show version and help
    ocode --version
    ocode --help

**13\. ERROR HANDLING & VALIDATION**

*   Check if Ollama is running (API connectivity test)
*   Graceful error messages for missing models
*   File not found errors with helpful suggestions
*   Network timeout handling
*   Keyboard interrupt (Ctrl+C) handling
*   Validate file paths before operations
*   Confirm destructive operations (file modifications, command execution)

**14\. USER EXPERIENCE ENHANCEMENTS**

*   Welcome banner with ASCII art and version info
*   Loading spinners for API calls
*   Progress bars for multi-file operations
*   Color-coded message types (user=blue, assistant=green, system=yellow, error=red)
*   Auto-complete for file paths
*   Command history navigation (up/down arrows)
*   Graceful shutdown with session save prompt

**15\. DOCUMENTATION (README.md)** Include comprehensive README with:

*   Project description and features overview
*   Installation instructions (pip install, from source)
*   Quick start guide with examples
*   Configuration options explanation
*   Command reference table
*   Usage examples for each feature
*   Troubleshooting section
*   Contributing guidelines
*   License (MIT recommended)

**16\. ADDITIONAL FILES TO CREATE**

*   `requirements.txt` - All dependencies
*   `setup.py` or `pyproject.toml` - Package configuration
*   `.gitignore` - Python standard ignores
*   `LICENSE` - MIT or Apache 2.0
*   `CHANGELOG.md` - Version history
*   `tests/` directory with basic unit tests
*   Example configuration in `examples/`

**17\. CODE QUALITY REQUIREMENTS**

*   Follow PEP 8 style guidelines
*   Type hints for all functions
*   Docstrings for all public methods (Google style)
*   Modular, reusable code structure
*   Exception handling throughout
*   Logging for debugging (optional --verbose flag)
*   No hardcoded values (use constants)

**OUTPUT DELIVERABLES:** Provide complete, functional code for:

1.  Full package structure (all .py files)
2.  setup.py or pyproject.toml
3.  requirements.txt
4.  Comprehensive README.md
5.  Example usage scripts
6.  Basic test suite

Ensure the code is production-ready, well-commented, and follows Python best practices. The application should work immediately after `pip install` and first-time configuration.