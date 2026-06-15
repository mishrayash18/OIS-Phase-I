"""
Pydantic models for Repository Mining Engine.

Provides strongly typed data structures for analyzing git repositories.
"""

from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class AuthorMetrics(BaseModel):
    """Metrics for a single contributor/author."""

    name: str = Field(..., description="Author name")
    email: str = Field(..., description="Author email address")
    commit_count: int = Field(default=0, description="Total number of commits by author")
    files_modified: int = Field(default=0, description="Total number of unique files modified")
    total_insertions: int = Field(default=0, description="Total lines inserted by author")
    total_deletions: int = Field(default=0, description="Total lines deleted by author")
    first_commit_date: Optional[datetime] = Field(
        default=None, description="Date of first commit"
    )
    last_commit_date: Optional[datetime] = Field(
        default=None, description="Date of last commit"
    )

    @property
    def net_lines_changed(self) -> int:
        """Calculate net lines changed (insertions - deletions)."""
        return self.total_insertions - self.total_deletions


class FileChangeMetrics(BaseModel):
    """Metrics for changes to a specific file."""

    file_path: str = Field(..., description="Path to the file")
    commit_count: int = Field(default=0, description="Number of commits touching this file")
    total_insertions: int = Field(default=0, description="Total lines inserted")
    total_deletions: int = Field(default=0, description="Total lines deleted")
    contributors: List[str] = Field(default_factory=list, description="List of contributors")
    first_modified: Optional[datetime] = Field(
        default=None, description="Date of first modification"
    )
    last_modified: Optional[datetime] = Field(
        default=None, description="Date of last modification"
    )

    @property
    def net_lines_changed(self) -> int:
        """Calculate net lines changed."""
        return self.total_insertions - self.total_deletions

    @property
    def churn_rate(self) -> float:
        """Calculate churn rate (deletions / insertions)."""
        if self.total_insertions == 0:
            return 0.0
        return self.total_deletions / self.total_insertions


class CommitMetrics(BaseModel):
    """Metrics for a single commit."""

    commit_hash: str = Field(..., description="Git commit hash")
    author_name: str = Field(..., description="Author name")
    author_email: str = Field(..., description="Author email")
    timestamp: datetime = Field(..., description="Commit timestamp")
    message: str = Field(..., description="Commit message")
    files_changed: int = Field(default=0, description="Number of files changed")
    insertions: int = Field(default=0, description="Lines inserted")
    deletions: int = Field(default=0, description="Lines deleted")


class CommitFrequencyMetrics(BaseModel):
    """Metrics for commit frequency analysis."""

    total_commits: int = Field(default=0, description="Total number of commits")
    commits_per_author: Dict[str, int] = Field(
        default_factory=dict, description="Commits per author"
    )
    commits_by_date: Dict[str, int] = Field(
        default_factory=dict, description="Commits per date (YYYY-MM-DD)"
    )
    average_commits_per_day: float = Field(
        default=0.0, description="Average commits per day"
    )
    active_days: int = Field(default=0, description="Number of days with commits")


class RepositoryMiningResults(BaseModel):
    """Complete mining results for a repository."""

    repository_path: str = Field(..., description="Path to the repository")
    analysis_timestamp: datetime = Field(
        default_factory=datetime.now, description="Timestamp of analysis"
    )
    commit_frequency: CommitFrequencyMetrics = Field(
        ..., description="Commit frequency metrics"
    )
    file_changes: Dict[str, FileChangeMetrics] = Field(
        default_factory=dict, description="File change metrics by file path"
    )
    authors: Dict[str, AuthorMetrics] = Field(
        default_factory=dict, description="Author metrics by author email"
    )
    recent_commits: List[CommitMetrics] = Field(
        default_factory=list, description="List of recent commits (up to limit)"
    )
    total_authors: int = Field(default=0, description="Total number of unique authors")
    total_files_modified: int = Field(default=0, description="Total unique files modified")
    analysis_period_days: Optional[int] = Field(
        default=None, description="Number of days analyzed"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "repository_path": "/path/to/repo",
                "analysis_timestamp": "2026-06-15T10:00:00",
                "commit_frequency": {
                    "total_commits": 100,
                    "commits_per_author": {"author@example.com": 50},
                    "commits_by_date": {"2026-06-15": 5},
                    "average_commits_per_day": 1.5,
                    "active_days": 67,
                },
                "file_changes": {},
                "authors": {},
                "recent_commits": [],
                "total_authors": 2,
                "total_files_modified": 10,
                "analysis_period_days": 100,
            }
        }
    )


print(help(Field))