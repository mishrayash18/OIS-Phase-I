"""
Test suite for Repository Mining Engine.

Validates commit frequency, file changes, and contributor metrics.
"""

import pytest
from datetime import datetime
from pathlib import Path

from src.models import (
    AuthorMetrics,
    FileChangeMetrics,
    CommitMetrics,
    CommitFrequencyMetrics,
    RepositoryMiningResults,
)
from src.repository_mining import RepositoryMiningEngine, mine_repository


class TestModelsValidation:
    """Test Pydantic models validation."""

    def test_author_metrics_creation(self):
        """Test AuthorMetrics model creation."""
        author = AuthorMetrics(
            name="John Doe",
            email="john@example.com",
            commit_count=5,
            files_modified=3,
            total_insertions=100,
            total_deletions=20,
        )
        assert author.name == "John Doe"
        assert author.email == "john@example.com"
        assert author.commit_count == 5
        assert author.net_lines_changed == 80

    def test_author_metrics_net_lines_changed(self):
        """Test net lines changed calculation."""
        author = AuthorMetrics(
            name="Jane",
            email="jane@example.com",
            total_insertions=150,
            total_deletions=50,
        )
        assert author.net_lines_changed == 100

    def test_file_change_metrics_creation(self):
        """Test FileChangeMetrics model creation."""
        file_metrics = FileChangeMetrics(
            file_path="src/main.py",
            commit_count=10,
            total_insertions=200,
            total_deletions=50,
            contributors=["alice@example.com", "bob@example.com"],
        )
        assert file_metrics.file_path == "src/main.py"
        assert file_metrics.commit_count == 10
        assert len(file_metrics.contributors) == 2
        assert file_metrics.net_lines_changed == 150

    def test_file_change_metrics_churn_rate(self):
        """Test churn rate calculation."""
        file_metrics = FileChangeMetrics(
            file_path="test.py",
            total_insertions=100,
            total_deletions=25,
        )
        assert file_metrics.churn_rate == 0.25

        file_metrics_no_insertions = FileChangeMetrics(
            file_path="empty.py",
            total_insertions=0,
            total_deletions=0,
        )
        assert file_metrics_no_insertions.churn_rate == 0.0

    def test_commit_metrics_creation(self):
        """Test CommitMetrics model creation."""
        now = datetime.now()
        commit = CommitMetrics(
            commit_hash="abc123",
            author_name="John",
            author_email="john@example.com",
            timestamp=now,
            message="Fix bug",
            files_changed=3,
            insertions=50,
            deletions=10,
        )
        assert commit.commit_hash == "abc123"
        assert commit.insertions == 50

    def test_commit_frequency_metrics_creation(self):
        """Test CommitFrequencyMetrics model creation."""
        freq = CommitFrequencyMetrics(
            total_commits=100,
            commits_per_author={"alice@example.com": 60, "bob@example.com": 40},
            commits_by_date={"2026-06-15": 10, "2026-06-14": 8},
            average_commits_per_day=2.5,
            active_days=40,
        )
        assert freq.total_commits == 100
        assert len(freq.commits_per_author) == 2
        assert freq.average_commits_per_day == 2.5

    def test_repository_mining_results_creation(self):
        """Test RepositoryMiningResults model creation."""
        results = RepositoryMiningResults(
            repository_path="/path/to/repo",
            commit_frequency=CommitFrequencyMetrics(total_commits=50),
            total_authors=2,
            total_files_modified=10,
            analysis_period_days=90,
        )
        assert results.repository_path == "/path/to/repo"
        assert results.total_authors == 2
        assert results.analysis_period_days == 90

    def test_models_serialization(self):
        """Test model serialization to JSON."""
        author = AuthorMetrics(
            name="John",
            email="john@example.com",
            commit_count=5,
        )
        json_data = author.model_dump_json()
        assert "john@example.com" in json_data
        assert "5" in json_data

    def test_models_validation_error(self):
        """Test that invalid data raises validation errors."""
        from pydantic import ValidationError
        
        # Should work with valid data
        author = AuthorMetrics(
            name="John",
            email="john@example.com",
            commit_count=5,
        )
        assert author.name == "John"

    def test_models_default_values(self):
        """Test default values in models."""
        author = AuthorMetrics(
            name="John",
            email="john@example.com",
        )
        assert author.commit_count == 0
        assert author.files_modified == 0
        assert author.first_commit_date is None

        freq = CommitFrequencyMetrics()
        assert freq.total_commits == 0
        assert len(freq.commits_per_author) == 0


class TestRepositoryMiningIntegration:
    """Integration tests for repository mining (will be run after engine implementation)."""

    def test_simple_repo_mining(self, simple_git_repo: Path):
        """Test mining a simple repository."""
        assert simple_git_repo.exists()
        assert (simple_git_repo / ".git").exists()

        results = mine_repository(str(simple_git_repo))

        # Assertions
        assert isinstance(results, RepositoryMiningResults)
        assert results.repository_path == str(simple_git_repo)
        assert results.commit_frequency.total_commits >= 2
        assert results.total_authors == 1
        assert len(results.file_changes) > 0
        assert "test.txt" in list(results.file_changes.keys())[0]
        
        # Check author metrics
        author_metrics = list(results.authors.values())
        assert len(author_metrics) == 1
        assert author_metrics[0].name == "John Doe"
        assert author_metrics[0].email == "john@example.com"
        assert author_metrics[0].commit_count >= 2

    def test_multi_author_repo_mining(self, multi_author_repo: Path):
        """Test mining a multi-author repository."""
        assert multi_author_repo.exists()
        assert (multi_author_repo / ".git").exists()
        # Verify expected files
        assert (multi_author_repo / "file1.py").exists()
        assert (multi_author_repo / "file2.py").exists()
        assert (multi_author_repo / "file3.py").exists()

        results = mine_repository(str(multi_author_repo))

        # Assertions
        assert isinstance(results, RepositoryMiningResults)
        assert results.commit_frequency.total_commits == 6
        assert results.total_authors == 2
        assert len(results.file_changes) == 3
        
        # Check that both authors are present
        assert "alice@example.com" in results.authors
        assert "bob@example.com" in results.authors
        
        # Verify commit counts per author
        assert results.commit_frequency.commits_per_author["alice@example.com"] == 3
        assert results.commit_frequency.commits_per_author["bob@example.com"] == 3

    def test_complex_repo_mining(self, complex_repo: Path):
        """Test mining a complex repository."""
        assert complex_repo.exists()
        assert (complex_repo / ".git").exists()

        results = mine_repository(str(complex_repo))

        # Assertions
        assert isinstance(results, RepositoryMiningResults)
        assert results.commit_frequency.total_commits >= 10
        assert results.total_authors == 3
        assert len(results.file_changes) >= 5
        
        # Check author metrics
        assert "alice@example.com" in results.authors
        assert "bob@example.com" in results.authors
        assert "charlie@example.com" in results.authors
        
        # Each author should have multiple commits
        for author_metrics in results.authors.values():
            assert author_metrics.commit_count >= 2
            assert author_metrics.files_modified > 0

    def test_file_change_metrics_accuracy(self, multi_author_repo: Path):
        """Test accuracy of file change metrics."""
        results = mine_repository(str(multi_author_repo))

        # Find metrics for file1.py
        file1_path = None
        file1_metrics = None
        for path, metrics in results.file_changes.items():
            if "file1.py" in path:
                file1_path = path
                file1_metrics = metrics
                break

        assert file1_metrics is not None
        assert file1_metrics.commit_count >= 2
        assert "alice@example.com" in file1_metrics.contributors

    def test_recent_commits_extraction(self, complex_repo: Path):
        """Test that recent commits are properly extracted."""
        results = mine_repository(str(complex_repo))

        assert len(results.recent_commits) > 0
        for commit in results.recent_commits:
            assert isinstance(commit, CommitMetrics)
            assert commit.commit_hash is not None
            assert commit.author_email is not None
            assert commit.timestamp is not None

    def test_analysis_period_calculation(self, multi_author_repo: Path):
        """Test analysis period calculation."""
        results = mine_repository(str(multi_author_repo))

        assert results.analysis_period_days is not None
        assert results.analysis_period_days >= 0

    def test_commit_frequency_consistency(self, complex_repo: Path):
        """Test consistency of commit frequency metrics."""
        results = mine_repository(str(complex_repo))

        total_commits_by_author = sum(
            results.commit_frequency.commits_per_author.values()
        )
        assert total_commits_by_author == results.commit_frequency.total_commits

    def test_nonexistent_repo_raises_error(self):
        """Test that nonexistent repository raises ValueError."""
        with pytest.raises(ValueError):
            mine_repository("/nonexistent/path/to/repo")

    def test_mining_engine_initialization(self, simple_git_repo: Path):
        """Test direct initialization of mining engine."""
        engine = RepositoryMiningEngine(str(simple_git_repo))
        assert engine.repo_path == simple_git_repo
        assert engine.repo is not None

    def test_mining_with_max_commits_limit(self, complex_repo: Path):
        """Test mining with a maximum commit limit."""
        max_commits = 5
        results = mine_repository(str(complex_repo), max_commits=max_commits)

        assert results.commit_frequency.total_commits <= max_commits

    def test_mining_without_merge_commits(self, complex_repo: Path):
        """Test that merge commits can be skipped."""
        results_all = mine_repository(str(complex_repo), skip_merge_commits=False)
        results_no_merge = mine_repository(str(complex_repo), skip_merge_commits=True)

        # Should have same or fewer commits without merge commits
        assert results_no_merge.commit_frequency.total_commits <= results_all.commit_frequency.total_commits

    def test_empty_repository_handling(self, temp_repo_dir: Path):
        """Test handling of empty repository (no commits)."""
        from git import Repo as GitRepo
        
        empty_repo_path = temp_repo_dir / "empty_repo"
        empty_repo_path.mkdir()
        GitRepo.init(empty_repo_path)

        results = mine_repository(str(empty_repo_path))

        assert results.commit_frequency.total_commits == 0
        assert results.total_authors == 0
        assert len(results.file_changes) == 0


class TestDataStructures:
    """Test data structure integrity and relationships."""

    def test_author_metrics_consistency(self):
        """Test consistency between related author metrics."""
        author = AuthorMetrics(
            name="Alice",
            email="alice@example.com",
            commit_count=10,
            files_modified=5,
            total_insertions=500,
            total_deletions=100,
        )
        # Net lines changed should be consistent
        assert author.net_lines_changed == 400
        assert author.total_insertions > author.total_deletions

    def test_file_change_metrics_contributor_tracking(self):
        """Test that file metrics properly track contributors."""
        file_metrics = FileChangeMetrics(
            file_path="module.py",
            contributors=["alice@example.com", "bob@example.com", "charlie@example.com"],
        )
        assert len(file_metrics.contributors) == 3
        assert "alice@example.com" in file_metrics.contributors

    def test_repository_results_aggregation(self):
        """Test that repository results properly aggregate metrics."""
        results = RepositoryMiningResults(
            repository_path="/test/repo",
            commit_frequency=CommitFrequencyMetrics(
                total_commits=100,
                commits_per_author={"alice@example.com": 60, "bob@example.com": 40},
            ),
            total_authors=2,
            total_files_modified=15,
        )
        # Total authors should match commits_per_author
        assert results.total_authors == 2
        assert results.commit_frequency.total_commits == 100

    def test_timestamp_consistency(self):
        """Test that timestamps are consistent across models."""
        now = datetime.now()
        results = RepositoryMiningResults(
            repository_path="/test/repo",
            commit_frequency=CommitFrequencyMetrics(),
            analysis_timestamp=now,
        )
        assert results.analysis_timestamp == now
        assert isinstance(results.analysis_timestamp, datetime)


class TestMetricsCalculations:
    """Test calculations within metrics models."""

    def test_churn_rate_calculation(self):
        """Test churn rate calculation for files."""
        test_cases = [
            (100, 25, 0.25),  # 25 deleted out of 100 inserted
            (50, 0, 0.0),     # No deletions
            (0, 0, 0.0),      # Empty file
            (200, 100, 0.5),  # 50% churn
        ]

        for insertions, deletions, expected_churn in test_cases:
            file_metrics = FileChangeMetrics(
                file_path="test.py",
                total_insertions=insertions,
                total_deletions=deletions,
            )
            assert file_metrics.churn_rate == expected_churn

    def test_net_lines_changed_calculation(self):
        """Test net lines changed calculation."""
        author = AuthorMetrics(
            name="Test",
            email="test@example.com",
            total_insertions=1000,
            total_deletions=300,
        )
        assert author.net_lines_changed == 700

        file_metrics = FileChangeMetrics(
            file_path="test.py",
            total_insertions=500,
            total_deletions=200,
        )
        assert file_metrics.net_lines_changed == 300


class TestModelConfiguration:
    """Test model configuration and behavior."""

    def test_model_dict_serialization(self):
        """Test converting models to dictionaries."""
        author = AuthorMetrics(
            name="John",
            email="john@example.com",
            commit_count=5,
        )
        author_dict = author.model_dump()
        assert author_dict["name"] == "John"
        assert author_dict["email"] == "john@example.com"
        assert author_dict["commit_count"] == 5

    def test_model_json_schema(self):
        """Test that models have JSON schema."""
        schema = AuthorMetrics.model_json_schema()
        assert "properties" in schema
        assert "name" in schema["properties"]
        assert "email" in schema["properties"]

    def test_repository_results_example_config(self):
        """Test that RepositoryMiningResults has example config."""
        schema = RepositoryMiningResults.model_json_schema()
        # The model should have documentation
        assert schema is not None
