"""
Repository Mining Engine for analyzing git repositories.

Extracts commit frequency, file changes, and contributor metrics using GitPython.
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

from git import Repo, GitCommandError
from git.objects.commit import Commit

from src.models import (
    AuthorMetrics,
    FileChangeMetrics,
    CommitMetrics,
    CommitFrequencyMetrics,
    RepositoryMiningResults,
)


class RepositoryMiningEngine:
    """
    Engine for mining and analyzing git repository history.

    Provides methods to extract metrics about commits, files, and contributors.
    """

    def __init__(self, repo_path: str):
        """
        Initialize the mining engine with a repository path.

        Args:
            repo_path: Path to the git repository

        Raises:
            ValueError: If the path is not a valid git repository
        """
        self.repo_path = Path(repo_path)

        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")

        try:
            self.repo = Repo(self.repo_path)
        except Exception as e:
            raise ValueError(f"Invalid git repository: {repo_path}") from e

    def analyze(
        self, max_commits: Optional[int] = None, skip_merge_commits: bool = True
    ) -> RepositoryMiningResults:
        """
        Perform full analysis of the repository.

        Args:
            max_commits: Maximum number of commits to analyze (None = all)
            skip_merge_commits: Whether to skip merge commits

        Returns:
            Complete repository mining results
        """
        commits = self._get_commits(max_commits, skip_merge_commits)

        if not commits:
            return RepositoryMiningResults(
                repository_path=str(self.repo_path),
                commit_frequency=CommitFrequencyMetrics(),
            )

        commit_frequency = self._analyze_commit_frequency(commits)
        file_changes = self._analyze_file_changes(commits)
        authors = self._analyze_authors(commits)
        recent_commits = self._extract_recent_commits(commits, limit=20)

        analysis_period_days = self._calculate_analysis_period(commits)

        return RepositoryMiningResults(
            repository_path=str(self.repo_path),
            commit_frequency=commit_frequency,
            file_changes=file_changes,
            authors=authors,
            recent_commits=recent_commits,
            total_authors=len(authors),
            total_files_modified=len(file_changes),
            analysis_period_days=analysis_period_days,
        )

    def _get_commits(
        self, max_commits: Optional[int], skip_merge_commits: bool
    ) -> List[Commit]:
        """
        Retrieve commits from the repository.

        Args:
            max_commits: Maximum commits to retrieve
            skip_merge_commits: Whether to skip merge commits

        Returns:
            List of git commits
        """
        try:
            if not self.repo.head.is_valid():
                return []

            commits = list(self.repo.iter_commits())

            if skip_merge_commits:
                commits = [c for c in commits if len(c.parents) <= 1]

            if max_commits:
                commits = commits[:max_commits]

            return commits
        except GitCommandError:
            return []

    def _analyze_commit_frequency(self, commits: List[Commit]) -> CommitFrequencyMetrics:
        """
        Analyze commit frequency metrics.

        Args:
            commits: List of commits to analyze

        Returns:
            Commit frequency metrics
        """
        commits_per_author: Dict[str, int] = defaultdict(int)
        commits_by_date: Dict[str, int] = defaultdict(int)

        for commit in commits:
            author_email = commit.author.email
            commits_per_author[author_email] += 1

            # Format date as YYYY-MM-DD
            commit_date = datetime.fromtimestamp(commit.committed_date)
            date_str = commit_date.strftime("%Y-%m-%d")
            commits_by_date[date_str] += 1

        # Calculate active days
        active_days = len(commits_by_date)

        # Calculate average commits per day
        if active_days > 0:
            avg_commits_per_day = len(commits) / active_days
        else:
            avg_commits_per_day = 0.0

        return CommitFrequencyMetrics(
            total_commits=len(commits),
            commits_per_author=dict(commits_per_author),
            commits_by_date=dict(commits_by_date),
            average_commits_per_day=avg_commits_per_day,
            active_days=active_days,
        )

    def _analyze_file_changes(self, commits: List[Commit]) -> Dict[str, FileChangeMetrics]:
        """
        Analyze changes to each file.

        Args:
            commits: List of commits to analyze

        Returns:
            Dictionary mapping file paths to their metrics
        """
        file_metrics: Dict[str, FileChangeMetrics] = defaultdict(
            lambda: FileChangeMetrics(file_path="")
        )
        file_contributors: Dict[str, set] = defaultdict(set)

        for commit in commits:
            try:
                # Get stats for this commit
                stats = commit.stats.files

                for file_path, changes in stats.items():
                    if file_path not in file_metrics:
                        file_metrics[file_path] = FileChangeMetrics(file_path=file_path)

                    file_metrics[file_path].commit_count += 1
                    file_metrics[file_path].total_insertions += changes.get("insertions", 0)
                    file_metrics[file_path].total_deletions += changes.get("deletions", 0)

                    # Track contributors
                    file_contributors[file_path].add(commit.author.email)

                    # Update modification dates
                    commit_time = datetime.fromtimestamp(commit.committed_date)
                    if file_metrics[file_path].first_modified is None:
                        file_metrics[file_path].first_modified = commit_time
                    file_metrics[file_path].last_modified = commit_time

            except Exception:
                # Skip commits with parsing errors
                continue

        # Convert contributor sets to lists
        for file_path in file_metrics:
            file_metrics[file_path].contributors = list(file_contributors[file_path])

        return dict(file_metrics)

    def _analyze_authors(self, commits: List[Commit]) -> Dict[str, AuthorMetrics]:
        """
        Analyze contributor/author metrics.

        Args:
            commits: List of commits to analyze

        Returns:
            Dictionary mapping author emails to their metrics
        """
        authors: Dict[str, AuthorMetrics] = {}

        for commit in commits:
            email = commit.author.email
            name = commit.author.name

            if email not in authors:
                authors[email] = AuthorMetrics(
                    name=name,
                    email=email,
                )

            author = authors[email]
            author.commit_count += 1

            # Update name if not set (take most recent)
            if author.name != name:
                author.name = name

            # Track files modified
            try:
                files_in_commit = set(commit.stats.files.keys())
                current_files = set(author.files_modified) if isinstance(author.files_modified, list) else set()
                author.files_modified = len(files_in_commit.union(current_files if not isinstance(author.files_modified, int) else set()))
            except Exception:
                pass

            # Add insertions and deletions
            try:
                for file_path, changes in commit.stats.files.items():
                    author.total_insertions += changes.get("insertions", 0)
                    author.total_deletions += changes.get("deletions", 0)
            except Exception:
                pass

            # Update dates
            commit_time = datetime.fromtimestamp(commit.committed_date)
            if author.first_commit_date is None:
                author.first_commit_date = commit_time
            author.last_commit_date = commit_time

        # Fix files_modified count (it was being set to a set union length)
        all_modified_files: Dict[str, set] = defaultdict(set)
        for commit in commits:
            email = commit.author.email
            try:
                for file_path in commit.stats.files.keys():
                    all_modified_files[email].add(file_path)
            except Exception:
                pass

        for email, files in all_modified_files.items():
            if email in authors:
                authors[email].files_modified = len(files)

        return authors

    def _extract_recent_commits(self, commits: List[Commit], limit: int = 20) -> List[CommitMetrics]:
        """
        Extract recent commits as CommitMetrics objects.

        Args:
            commits: List of commits to extract from
            limit: Maximum number of recent commits to extract

        Returns:
            List of recent commits as CommitMetrics
        """
        recent = []
        for commit in commits[:limit]:
            try:
                stats = commit.stats.files
                total_insertions = sum(s.get("insertions", 0) for s in stats.values())
                total_deletions = sum(s.get("deletions", 0) for s in stats.values())

                commit_metric = CommitMetrics(
                    commit_hash=commit.hexsha[:7],
                    author_name=commit.author.name,
                    author_email=commit.author.email,
                    timestamp=datetime.fromtimestamp(commit.committed_date),
                    message=commit.message.strip(),
                    files_changed=len(stats),
                    insertions=total_insertions,
                    deletions=total_deletions,
                )
                recent.append(commit_metric)
            except Exception:
                continue

        return recent

    def _calculate_analysis_period(self, commits: List[Commit]) -> Optional[int]:
        """
        Calculate the number of days between first and last commit.

        Args:
            commits: List of commits to analyze

        Returns:
            Number of days, or None if unable to calculate
        """
        if len(commits) < 2:
            return None

        first_commit = commits[-1]  # Oldest commit
        last_commit = commits[0]    # Newest commit

        first_time = datetime.fromtimestamp(first_commit.committed_date)
        last_time = datetime.fromtimestamp(last_commit.committed_date)

        delta = last_time - first_time
        return delta.days


def mine_repository(
    repo_path: str,
    max_commits: Optional[int] = None,
    skip_merge_commits: bool = True,
) -> RepositoryMiningResults:
    """
    Mine a git repository for metrics.

    Args:
        repo_path: Path to the git repository
        max_commits: Maximum number of commits to analyze
        skip_merge_commits: Whether to skip merge commits

    Returns:
        Complete repository mining results with strongly typed Pydantic models

    Raises:
        ValueError: If the repository path is invalid

    Example:
        >>> results = mine_repository("/path/to/repo")
        >>> print(f"Total commits: {results.commit_frequency.total_commits}")
        >>> print(f"Authors: {results.total_authors}")
    """
    engine = RepositoryMiningEngine(repo_path)
    return engine.analyze(max_commits=max_commits, skip_merge_commits=skip_merge_commits)


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.repository_mining <repo_path> [max_commits]")
        sys.exit(1)

    repo_path = sys.argv[1]
    max_commits = int(sys.argv[2]) if len(sys.argv) > 2 else None

    try:
        results = mine_repository(repo_path, max_commits=max_commits)
        print(json.dumps(results.model_dump(mode="json"), indent=2, default=str))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
