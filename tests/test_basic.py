"""Basic tests for Ollama Code CLI."""

import unittest
from pathlib import Path
import sys
import tempfile
import os

# Add src to path so we can import the modules
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ollama_code_cli.file_operations import FileManager
from ollama_code_cli.git_integration import GitManager


class TestFileManager(unittest.TestCase):
    def setUp(self):
        self.file_manager = FileManager()

    def test_read_write_file(self):
        """Test reading and writing a file."""
        test_file = "test_temp_file.txt"
        test_content = "This is a test file."

        # Write file
        success = self.file_manager.write_file(test_file, test_content)
        self.assertTrue(success)

        # Read file
        content = self.file_manager.read_file(test_file)
        self.assertEqual(content, test_content)

        # Clean up
        Path(test_file).unlink(missing_ok=True)

    def test_get_file_tree(self):
        """Test getting a file tree."""
        # Create a temporary directory structure for testing
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create some test files
            (Path(temp_dir) / "file1.txt").touch()
            subdir = Path(temp_dir) / "subdir"
            subdir.mkdir()
            (subdir / "file2.py").touch()

            # Change to temp directory to test file tree
            original_cwd = os.getcwd()
            os.chdir(temp_dir)

            try:
                tree = self.file_manager.get_file_tree(".", max_depth=2)
                self.assertIsInstance(tree, str)
                self.assertIn("file1.txt", tree)
                self.assertIn("subdir/", tree)
                self.assertIn("file2.py", tree)
            finally:
                os.chdir(original_cwd)


class TestGitManager(unittest.TestCase):
    def test_git_detection(self):
        """Test that GitManager can detect if we're in a git repo."""
        git_manager = GitManager()
        # This test will pass regardless of whether we're in a git repo
        # since the GitManager handles both cases
        self.assertIsInstance(git_manager.is_git_repo(), bool)


if __name__ == '__main__':
    unittest.main()