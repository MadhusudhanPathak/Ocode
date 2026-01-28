"""Changelog management for Ollama Code CLI."""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from rich.console import Console

console = Console()


class ChangelogManager:
    def __init__(self):
        self.changelog_file = Path("local.md")
    
    def update_changelog(self, session_summary: Dict[str, Any]):
        """Update the local.md changelog file with session summary."""
        # Create the changelog content
        changelog_entry = self._format_changelog_entry(session_summary)
        
        # Read existing content
        existing_content = ""
        if self.changelog_file.exists():
            with open(self.changelog_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Write new content with existing content appended
        with open(self.changelog_file, 'w', encoding='utf-8') as f:
            f.write(changelog_entry)
            if existing_content:
                f.write("\n\n---\n\n")
                f.write(existing_content)
    
    def _format_changelog_entry(self, session_summary: Dict[str, Any]) -> str:
        """Format a session summary into a changelog entry."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        model = session_summary.get('model', 'unknown')
        duration = session_summary.get('duration', 'unknown')
        summary = session_summary.get('summary', 'No summary provided')
        files_accessed = session_summary.get('files_accessed', [])
        commands_executed = session_summary.get('commands_executed', [])
        files_modified = session_summary.get('files_modified', [])
        
        # Create the markdown content
        content = f"# Ollama Code CLI - Project Changelog\n\n"
        content += f"## Session: {timestamp}\n"
        content += f"**Model:** {model}\n"
        content += f"**Duration:** {duration}\n\n"
        
        content += "### Summary\n"
        content += f"{summary}\n\n"
        
        if files_accessed:
            content += "### Files Accessed\n"
            for file_path in files_accessed:
                content += f"- {file_path}\n"
            content += "\n"
        
        if files_modified:
            content += "### Files Modified\n"
            for file_info in files_modified:
                content += f"- {file_info}\n"
            content += "\n"
        
        if commands_executed:
            content += "### Commands Executed\n"
            for command in commands_executed:
                content += f"- `{command}`\n"
            content += "\n"
        
        if session_summary.get('key_changes'):
            content += "### Key Changes\n"
            for change in session_summary.get('key_changes', []):
                content += f"- {change}\n"
            content += "\n"
        
        return content