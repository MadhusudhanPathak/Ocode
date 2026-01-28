"""Git integration for Ollama Code CLI."""

import os
from typing import Optional
from pathlib import Path

import git
from git import Repo
from rich.console import Console

console = Console()


class GitManager:
    def __init__(self):
        self.repo = self._find_repo()
    
    def _find_repo(self) -> Optional[Repo]:
        """Find the git repository for the current directory."""
        try:
            # Start from current directory and move up until we find a .git folder
            current_path = Path.cwd()
            while current_path != current_path.parent:
                git_path = current_path / '.git'
                if git_path.exists():
                    return Repo(current_path)
                current_path = current_path.parent
            return None
        except git.InvalidGitRepositoryError:
            return None
        except Exception:
            return None
    
    def is_git_repo(self) -> bool:
        """Check if the current directory is a git repository."""
        return self.repo is not None
    
    def status(self) -> str:
        """Get the git status."""
        if not self.repo:
            return "Not a git repository"
        
        try:
            # Get the status of the repository
            status_output = []
            
            # Untracked files
            untracked = self.repo.untracked_files
            if untracked:
                status_output.append("Untracked files:")
                for file in untracked:
                    status_output.append(f"  (use \"git add {file}\" to include in what will be committed)")
                    status_output.append(f"\t{file}")
                status_output.append("")
            
            # Modified files
            modified = [item.a_path for item in self.repo.index.diff(None)]
            if modified:
                status_output.append("Changes not staged for commit:")
                status_output.append("  (use \"git add <file>...\" to update what will be committed)")
                status_output.append("  (use \"git checkout -- <file>...\" to discard changes in working directory)")
                for file in modified:
                    status_output.append(f"\tmodified:   {file}")
                status_output.append("")
            
            # Staged files
            staged = [item.a_path for item in self.repo.index.diff("HEAD")]
            if staged:
                status_output.append("Changes to be committed:")
                status_output.append("  (use \"git reset HEAD <file>...\" to unstage)")
                for file in staged:
                    status_output.append(f"\tmodified:   {file}")
                status_output.append("")
            
            # Check for clean working directory
            if not untracked and not modified and not staged:
                status_output.append("nothing to commit, working tree clean")
            
            return "\n".join(status_output)
        except Exception as e:
            return f"Error getting git status: {str(e)}"
    
    def diff(self) -> str:
        """Get the git diff."""
        if not self.repo:
            return "Not a git repository"
        
        try:
            # Get diff of working directory
            diff_output = self.repo.git.diff()
            return diff_output
        except Exception as e:
            return f"Error getting git diff: {str(e)}"
    
    def log(self, num_commits: int = 5) -> str:
        """Get the git log."""
        if not self.repo:
            return "Not a git repository"
        
        try:
            commits = list(self.repo.iter_commits(max_count=num_commits))
            log_output = []
            
            for commit in commits:
                log_output.append(f"commit {commit.hexsha}")
                log_output.append(f"Author: {commit.author.name} <{commit.author.email}>")
                log_output.append(f"Date: {commit.committed_datetime}")
                log_output.append(f"    {commit.message}")
                log_output.append("")
            
            return "\n".join(log_output)
        except Exception as e:
            return f"Error getting git log: {str(e)}"
    
    def commit(self, message: str) -> str:
        """Stage all changes and commit with the given message."""
        if not self.repo:
            return "Not a git repository"
        
        try:
            # Add all changes
            self.repo.git.add(A=True)
            
            # Commit with message
            commit = self.repo.index.commit(message)
            
            return f"Successfully committed: {commit.hexsha[:8]} - {message}"
        except Exception as e:
            return f"Error committing changes: {str(e)}"
    
    def suggest_commit_message(self) -> str:
        """Analyze changes and suggest a commit message."""
        if not self.repo:
            return "Not a git repository"
        
        try:
            # Get the diff to analyze changes
            diff = self.repo.git.diff()
            
            # Simple heuristic to suggest commit message based on changes
            additions = 0
            deletions = 0
            files_changed = set()
            
            for line in diff.split('\n'):
                if line.startswith('+') and not line.startswith('+++'):
                    additions += 1
                elif line.startswith('-') and not line.startswith('---'):
                    deletions += 1
                elif line.startswith('diff --git'):
                    # Extract file names from diff header
                    parts = line.split()
                    if len(parts) >= 3:
                        old_file = parts[2].split('/')[-1]
                        new_file = parts[3].split('/')[-1]
                        files_changed.add(old_file)
                        files_changed.add(new_file)
            
            # Generate suggestion
            changes_desc = []
            if additions > 0:
                changes_desc.append(f"{additions} additions")
            if deletions > 0:
                changes_desc.append(f"{deletions} deletions")
            
            files_list = ", ".join(list(files_changed)[:3])  # Limit to first 3 files
            if len(files_changed) > 3:
                files_list += f" and {len(files_changed) - 3} more"
            
            suggestion = f"Update {files_list}" if files_list else "Minor updates"
            if changes_desc:
                suggestion += f" ({', '.join(changes_desc)})"
            
            return suggestion
        except Exception as e:
            return f"Error suggesting commit message: {str(e)}"
    
    def warn_if_dirty(self) -> bool:
        """Warn if the working directory has uncommitted changes."""
        if not self.repo:
            return False  # Not a git repo, so no concept of dirty
        
        try:
            # Check if there are any changes
            modified = [item.a_path for item in self.repo.index.diff(None)]
            untracked = self.repo.untracked_files
            
            if modified or untracked:
                console.print("[yellow]Warning: Working directory has uncommitted changes![/yellow]")
                console.print("[yellow]Consider committing your changes before proceeding.[/yellow]")
                return True
            return False
        except Exception:
            return False