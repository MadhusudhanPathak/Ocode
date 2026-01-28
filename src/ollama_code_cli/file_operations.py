"""File operations management for Ollama Code CLI."""

import os
import glob
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


class FileManager:
    def __init__(self):
        pass
    
    def read_file(self, filepath: str) -> str:
        """Read the content of a file."""
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        if not path.is_file():
            raise ValueError(f"Path is not a file: {filepath}")
        
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def read_multiple_files(self, filepatterns: List[str]) -> Dict[str, str]:
        """Read multiple files based on glob patterns."""
        all_files = set()
        
        for pattern in filepatterns:
            # Expand the pattern to find matching files
            expanded_files = glob.glob(pattern, recursive=True)
            all_files.update(expanded_files)
        
        results = {}
        for file_path in all_files:
            try:
                results[file_path] = self.read_file(file_path)
            except Exception as e:
                print(f"Warning: Could not read file {file_path}: {e}")
        
        return results
    
    def write_file(self, filepath: str, content: str, backup: bool = True) -> bool:
        """Write content to a file, with optional backup."""
        path = Path(filepath)
        
        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create backup if the file exists and backup is enabled
        if backup and path.exists():
            backup_path = path.with_suffix(path.suffix + f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            path.rename(backup_path)
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception as e:
            # If writing failed and we created a backup, restore it
            if backup and path.with_suffix(path.suffix + f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}").exists():
                # Find the most recent backup and restore it
                backups = list(path.parent.glob(f"{path.name}.backup_*"))
                if backups:
                    latest_backup = max(backups, key=os.path.getctime)
                    latest_backup.rename(path)
            raise e
    
    def get_file_tree(self, directory: str = ".", max_depth: int = 3) -> str:
        """Get a text representation of the file tree."""
        dir_path = Path(directory)
        if not dir_path.is_dir():
            raise ValueError(f"Path is not a directory: {directory}")
        
        def _tree_recursive(path, prefix="", depth=0):
            if depth > max_depth:
                return ""
            
            items = list(path.iterdir())
            items.sort(key=lambda x: (x.is_file(), x.name.lower()))
            
            tree_str = ""
            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                connector = "└── " if is_last else "├── "
                
                if item.is_dir():
                    tree_str += f"{prefix}{connector}{item.name}/\n"
                    extension = "    " if is_last else "│   "
                    tree_str += _tree_recursive(item, prefix + extension, depth + 1)
                else:
                    tree_str += f"{prefix}{connector}{item.name}\n"
            
            return tree_str
        
        return _tree_recursive(dir_path)
    
    def validate_file_path(self, filepath: str) -> bool:
        """Validate if a file path is safe and accessible."""
        try:
            path = Path(filepath).resolve()
            # Check if path is within the current working directory to prevent directory traversal
            Path(".").resolve().relative_to(path)  # This will raise ValueError if path is not within cwd
        except ValueError:
            # Path is outside of current directory
            return False
        except Exception:
            # Other path resolution errors
            return False
        
        return True