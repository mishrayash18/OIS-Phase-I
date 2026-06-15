"""
Pytest configuration and fixtures for Repository Mining Engine.

Provides mock repository setup and utilities for testing.
"""

import os
import shutil
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Generator

import pytest
from git import Repo, Actor


@pytest.fixture
def temp_repo_dir() -> Generator[Path, None, None]:
    """Create and clean up a temporary directory for test repositories."""
    temp_dir = Path(tempfile.mkdtemp())
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def simple_git_repo(temp_repo_dir: Path) -> Path:
    """
    Create a simple git repository with a single author and a few commits.

    Structure:
    - 2 commits
    - 1 file (test.txt)
    - 1 author
    """
    repo_path = temp_repo_dir / "simple_repo"
    repo_path.mkdir()

    repo = Repo.init(repo_path)
    author = Actor("John Doe", "john@example.com")

    # First commit
    test_file = repo_path / "test.txt"
    test_file.write_text("Hello World\n")
    repo.index.add(["test.txt"])
    commit_time = datetime.now(timezone.utc) - timedelta(days=10)
    commit1 = repo.index.commit(
        "Initial commit",
        author=author,
        committer=author,
        commit_date=commit_time,
    )

    # Second commit - modify file
    test_file.write_text("Hello World\nAdditional line\n")
    repo.index.add(["test.txt"])
    commit_time = datetime.now(timezone.utc) - timedelta(days=5)
    commit2 = repo.index.commit(
        "Add line to test file",
        author=author,
        committer=author,
        commit_date=commit_time,
    )

    return repo_path


@pytest.fixture
def multi_author_repo(temp_repo_dir: Path) -> Path:
    """
    Create a git repository with multiple authors.

    Structure:
    - 6 commits
    - 3 files
    - 2 authors
    """
    repo_path = temp_repo_dir / "multi_author_repo"
    repo_path.mkdir()

    repo = Repo.init(repo_path)
    author1 = Actor("Alice", "alice@example.com")
    author2 = Actor("Bob", "bob@example.com")

    # Author 1: Initial commit
    file1 = repo_path / "file1.py"
    file1.write_text("def hello():\n    print('Hello')\n")
    repo.index.add(["file1.py"])
    repo.index.commit(
        "Create file1",
        author=author1,
        committer=author1,
        commit_date=datetime.now(timezone.utc) - timedelta(days=30),
    )

    # Author 2: Add file2
    file2 = repo_path / "file2.py"
    file2.write_text("def world():\n    print('World')\n")
    repo.index.add(["file2.py"])
    repo.index.commit(
        "Create file2",
        author=author2,
        committer=author2,
        commit_date=datetime.now(timezone.utc) - timedelta(days=25),
    )

    # Author 1: Modify file1
    file1.write_text("def hello():\n    print('Hello World')\n")
    repo.index.add(["file1.py"])
    repo.index.commit(
        "Update hello function",
        author=author1,
        committer=author1,
        commit_date=datetime.now(timezone.utc) - timedelta(days=20),
    )

    # Author 2: Create file3
    file3 = repo_path / "file3.py"
    file3.write_text("def main():\n    hello()\n    world()\n")
    repo.index.add(["file3.py"])
    repo.index.commit(
        "Create main file",
        author=author2,
        committer=author2,
        commit_date=datetime.now(timezone.utc) - timedelta(days=15),
    )

    # Author 1: Modify file2
    file2.write_text("def world():\n    return 'World'\n")
    repo.index.add(["file2.py"])
    repo.index.commit(
        "Update world function",
        author=author1,
        committer=author1,
        commit_date=datetime.now(timezone.utc) - timedelta(days=10),
    )

    # Author 2: Modify file3 (multiple lines)
    file3_content = "def main():\n    hello()\n    world()\n    print('Done')\n    print('Finished')\n"
    file3.write_text(file3_content)
    repo.index.add(["file3.py"])
    repo.index.commit(
        "Enhance main function",
        author=author2,
        committer=author2,
        commit_date=datetime.now(timezone.utc) - timedelta(days=5),
    )

    return repo_path


@pytest.fixture
def complex_repo(temp_repo_dir: Path) -> Path:
    """
    Create a complex git repository with multiple files and operations.

    Structure:
    - 10+ commits
    - 5+ files
    - 3 authors
    - Various file operations (add, modify, delete)
    """
    repo_path = temp_repo_dir / "complex_repo"
    repo_path.mkdir()

    repo = Repo.init(repo_path)
    alice = Actor("Alice", "alice@example.com")
    bob = Actor("Bob", "bob@example.com")
    charlie = Actor("Charlie", "charlie@example.com")

    # Initial setup
    (repo_path / "README.md").write_text("# My Project\n")
    repo.index.add(["README.md"])
    repo.index.commit(
        "Initial commit",
        author=alice,
        committer=alice,
        commit_date=datetime.now(timezone.utc) - timedelta(days=60),
    )

    # Add main module
    (repo_path / "main.py").write_text(
        "def start():\n    print('Starting')\n"
    )
    repo.index.add(["main.py"])
    repo.index.commit(
        "Add main module",
        author=alice,
        committer=alice,
        commit_date=datetime.now(timezone.utc) - timedelta(days=55),
    )

    # Bob adds utils
    (repo_path / "utils.py").write_text(
        "def helper1():\n    pass\n\ndef helper2():\n    pass\n"
    )
    repo.index.add(["utils.py"])
    repo.index.commit(
        "Add utils module",
        author=bob,
        committer=bob,
        commit_date=datetime.now(timezone.utc) - timedelta(days=50),
    )

    # Charlie creates config
    (repo_path / "config.py").write_text(
        "CONFIG = {'debug': True, 'timeout': 30}\n"
    )
    repo.index.add(["config.py"])
    repo.index.commit(
        "Add configuration",
        author=charlie,
        committer=charlie,
        commit_date=datetime.now(timezone.utc) - timedelta(days=45),
    )

    # Alice updates README
    (repo_path / "README.md").write_text(
        "# My Project\n\n## Installation\nInstall dependencies\n"
    )
    repo.index.add(["README.md"])
    repo.index.commit(
        "Update README with installation",
        author=alice,
        committer=alice,
        commit_date=datetime.now(timezone.utc) - timedelta(days=40),
    )

    # Bob extends main
    (repo_path / "main.py").write_text(
        "def start():\n    print('Starting')\n    print('Processing')\n"
    )
    repo.index.add(["main.py"])
    repo.index.commit(
        "Enhance main function",
        author=bob,
        committer=bob,
        commit_date=datetime.now(timezone.utc) - timedelta(days=35),
    )

    # Charlie adds models
    (repo_path / "models.py").write_text(
        "class User:\n    def __init__(self, name):\n        self.name = name\n"
    )
    repo.index.add(["models.py"])
    repo.index.commit(
        "Add data models",
        author=charlie,
        committer=charlie,
        commit_date=datetime.now(timezone.utc) - timedelta(days=30),
    )

    # Alice modifies utils
    (repo_path / "utils.py").write_text(
        "def helper1():\n    return 'helper1'\n\ndef helper2():\n    return 'helper2'\n\ndef helper3():\n    pass\n"
    )
    repo.index.add(["utils.py"])
    repo.index.commit(
        "Refactor utils with return values",
        author=alice,
        committer=alice,
        commit_date=datetime.now(timezone.utc) - timedelta(days=25),
    )

    # Bob adds tests
    (repo_path / "test_main.py").write_text(
        "import pytest\n\ndef test_start():\n    pass\n"
    )
    repo.index.add(["test_main.py"])
    repo.index.commit(
        "Add tests for main",
        author=bob,
        committer=bob,
        commit_date=datetime.now(timezone.utc) - timedelta(days=20),
    )

    # Charlie updates config
    (repo_path / "config.py").write_text(
        "CONFIG = {'debug': False, 'timeout': 60, 'retries': 3}\n"
    )
    repo.index.add(["config.py"])
    repo.index.commit(
        "Update configuration with retries",
        author=charlie,
        committer=charlie,
        commit_date=datetime.now(timezone.utc) - timedelta(days=15),
    )

    # Alice adds documentation
    (repo_path / "DOCUMENTATION.md").write_text(
        "# Documentation\n\n## API\n### start()\nStarts the application\n"
    )
    repo.index.add(["DOCUMENTATION.md"])
    repo.index.commit(
        "Add API documentation",
        author=alice,
        committer=alice,
        commit_date=datetime.now(timezone.utc) - timedelta(days=10),
    )

    return repo_path
