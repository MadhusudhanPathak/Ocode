"""Session management for Ollama Code CLI."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

from rich.console import Console

console = Console()


class SessionManager:
    def __init__(self):
        self.history_dir = Path.home() / ".ollama-code" / "history"
        self.history_dir.mkdir(exist_ok=True)
    
    def create_new_session(self, model: str) -> Dict[str, Any]:
        """Create a new session."""
        session_id = str(uuid.uuid4())
        start_time = datetime.now().isoformat()
        
        session_data = {
            "session_id": session_id,
            "model": model,
            "start_time": start_time,
            "messages": [],
            "files_accessed": [],
            "commands_executed": [],
            "files_modified": []
        }
        
        return session_data
    
    def save_session(self, session_id: str, messages: List[Dict], context_files: List[str], commands_executed: Optional[List[str]] = None, files_modified: Optional[List[str]] = None):
        """Save the current session to a file."""
        session_file = self.history_dir / f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{session_id[:8]}.json"
        
        session_data = {
            "session_id": session_id,
            "model": "",  # Will be filled from the session object
            "start_time": "",
            "end_time": datetime.now().isoformat(),
            "messages": messages,
            "files_accessed": context_files,
            "commands_executed": commands_executed or [],
            "files_modified": files_modified or []
        }
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]Session saved to {session_file}[/green]")
    
    def update_session_messages(self, session_id: str, messages: List[Dict]):
        """Update the messages in a session (for ongoing sessions)."""
        # In a real implementation, we might want to store ongoing sessions differently
        # For now, we'll just track messages in memory during the session
        pass
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all saved sessions."""
        sessions = []
        for session_file in self.history_dir.glob("session_*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                    sessions.append({
                        "session_id": session_data.get("session_id", ""),
                        "model": session_data.get("model", ""),
                        "start_time": session_data.get("start_time", ""),
                        "end_time": session_data.get("end_time", ""),
                        "filename": session_file.name
                    })
            except Exception as e:
                console.print(f"[red]Error reading session file {session_file}: {e}[/red]")
        
        # Sort by start time (most recent first)
        sessions.sort(key=lambda x: x.get("start_time", ""), reverse=True)
        return sessions
    
    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load a session by ID."""
        for session_file in self.history_dir.glob(f"*{session_id[:8]}*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                console.print(f"[red]Error reading session file {session_file}: {e}[/red]")
        
        return None