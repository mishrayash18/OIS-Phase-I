"""
Utility functions for Repository Mining Engine.

Provides convenient helpers for analyzing repositories and formatting results.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List

from src.models import RepositoryMiningResults, AuthorMetrics, FileChangeMetrics
from src.repository_mining import mine_repository


class RepositoryAnalyzer:
    """Convenient interface for repository analysis and result formatting."""

    def __init__(self, repo_path: str):
        """Initialize analyzer with a repository path."""
        self.repo_path = repo_path
        self.results: Optional[RepositoryMiningResults] = None

    def analyze(
        self,
        max_commits: Optional[int] = None,
        skip_merge_commits: bool = True,
    ) -> RepositoryMiningResults:
        """
        Analyze the repository and cache results.

        Args:
            max_commits: Maximum commits to analyze
            skip_merge_commits: Whether to skip merge commits

        Returns:
            Mining results
        """
        self.results = mine_repository(
            self.repo_path,
            max_commits=max_commits,
            skip_merge_commits=skip_merge_commits,
        )
        return self.results

    def get_summary(self) -> Dict:
        """Get a summary of the analysis results."""
        if self.results is None:
            raise ValueError("Must call analyze() first")

        return {
            "repository_path": self.results.repository_path,
            "analysis_timestamp": self.results.analysis_timestamp.isoformat(),
            "total_commits": self.results.commit_frequency.total_commits,
            "total_authors": self.results.total_authors,
            "total_files_modified": self.results.total_files_modified,
            "analysis_period_days": self.results.analysis_period_days,
            "average_commits_per_day": self.results.commit_frequency.average_commits_per_day,
            "active_days": self.results.commit_frequency.active_days,
        }

    def get_top_contributors(self, limit: int = 10) -> List[Dict]:
        """
        Get top contributors by commit count.

        Args:
            limit: Maximum number of contributors to return

        Returns:
            List of top contributors with their metrics
        """
        if self.results is None:
            raise ValueError("Must call analyze() first")

        sorted_authors = sorted(
            self.results.authors.values(),
            key=lambda a: a.commit_count,
            reverse=True,
        )

        return [
            {
                "name": author.name,
                "email": author.email,
                "commits": author.commit_count,
                "files_modified": author.files_modified,
                "insertions": author.total_insertions,
                "deletions": author.total_deletions,
                "net_lines_changed": author.net_lines_changed,
            }
            for author in sorted_authors[:limit]
        ]

    def get_most_changed_files(self, limit: int = 10) -> List[Dict]:
        """
        Get files with most changes.

        Args:
            limit: Maximum number of files to return

        Returns:
            List of most changed files
        """
        if self.results is None:
            raise ValueError("Must call analyze() first")

        sorted_files = sorted(
            self.results.file_changes.values(),
            key=lambda f: f.commit_count,
            reverse=True,
        )

        return [
            {
                "file_path": file_metrics.file_path,
                "commits": file_metrics.commit_count,
                "insertions": file_metrics.total_insertions,
                "deletions": file_metrics.total_deletions,
                "net_lines_changed": file_metrics.net_lines_changed,
                "churn_rate": file_metrics.churn_rate,
                "contributors": len(file_metrics.contributors),
                "first_modified": file_metrics.first_modified.isoformat()
                if file_metrics.first_modified
                else None,
                "last_modified": file_metrics.last_modified.isoformat()
                if file_metrics.last_modified
                else None,
            }
            for file_metrics in sorted_files[:limit]
        ]

    def get_author_stats(self, email: str) -> Optional[Dict]:
        """
        Get statistics for a specific author.

        Args:
            email: Author email address

        Returns:
            Author statistics or None if not found
        """
        if self.results is None:
            raise ValueError("Must call analyze() first")

        if email not in self.results.authors:
            return None

        author = self.results.authors[email]
        return {
            "name": author.name,
            "email": author.email,
            "commits": author.commit_count,
            "files_modified": author.files_modified,
            "insertions": author.total_insertions,
            "deletions": author.total_deletions,
            "net_lines_changed": author.net_lines_changed,
            "first_commit": author.first_commit_date.isoformat()
            if author.first_commit_date
            else None,
            "last_commit": author.last_commit_date.isoformat()
            if author.last_commit_date
            else None,
        }

    def get_file_stats(self, file_path: str) -> Optional[Dict]:
        """
        Get statistics for a specific file.

        Args:
            file_path: Path to the file

        Returns:
            File statistics or None if not found
        """
        if self.results is None:
            raise ValueError("Must call analyze() first")

        for path, metrics in self.results.file_changes.items():
            if file_path in path or path.endswith(file_path):
                return {
                    "file_path": metrics.file_path,
                    "commits": metrics.commit_count,
                    "insertions": metrics.total_insertions,
                    "deletions": metrics.total_deletions,
                    "net_lines_changed": metrics.net_lines_changed,
                    "churn_rate": metrics.churn_rate,
                    "contributors": metrics.contributors,
                    "first_modified": metrics.first_modified.isoformat()
                    if metrics.first_modified
                    else None,
                    "last_modified": metrics.last_modified.isoformat()
                    if metrics.last_modified
                    else None,
                }

        return None

    def export_to_json(self, output_path: str) -> None:
        """
        Export results to JSON file.

        Args:
            output_path: Path to save JSON file
        """
        if self.results is None:
            raise ValueError("Must call analyze() first")

        output = self.results.model_dump(mode="json")
        with open(output_path, "w") as f:
            json.dump(output, f, indent=2, default=str)

    def export_summary_to_json(self, output_path: str) -> None:
        """
        Export summary to JSON file.

        Args:
            output_path: Path to save JSON file
        """
        summary = self.get_summary()
        summary["top_contributors"] = self.get_top_contributors(limit=5)
        summary["most_changed_files"] = self.get_most_changed_files(limit=5)

        with open(output_path, "w") as f:
            json.dump(summary, f, indent=2, default=str)


def print_analysis_report(analyzer: RepositoryAnalyzer) -> None:
    """
    Print a formatted analysis report.

    Args:
        analyzer: Analyzed repository analyzer instance
    """
    summary = analyzer.get_summary()

    print("=" * 80)
    print("REPOSITORY ANALYSIS REPORT")
    print("=" * 80)
    print(f"\nRepository: {summary['repository_path']}")
    print(f"Analysis Date: {summary['analysis_timestamp']}")
    print(f"\n--- OVERVIEW ---")
    print(f"Total Commits: {summary['total_commits']}")
    print(f"Total Authors: {summary['total_authors']}")
    print(f"Total Files Modified: {summary['total_files_modified']}")
    print(
        f"Analysis Period: {summary['analysis_period_days']} days"
        if summary["analysis_period_days"]
        else "N/A"
    )
    print(f"Average Commits/Day: {summary['average_commits_per_day']:.2f}")
    print(f"Active Days: {summary['active_days']}")

    print(f"\n--- TOP 5 CONTRIBUTORS ---")
    contributors = analyzer.get_top_contributors(limit=5)
    for i, author in enumerate(contributors, 1):
        print(f"\n{i}. {author['name']} ({author['email']})")
        print(f"   Commits: {author['commits']}")
        print(f"   Files Modified: {author['files_modified']}")
        print(f"   Insertions: {author['insertions']}")
        print(f"   Deletions: {author['deletions']}")
        print(f"   Net Lines: {author['net_lines_changed']}")

    print(f"\n--- TOP 5 CHANGED FILES ---")
    files = analyzer.get_most_changed_files(limit=5)
    for i, file_info in enumerate(files, 1):
        print(f"\n{i}. {file_info['file_path']}")
        print(f"   Commits: {file_info['commits']}")
        print(f"   Insertions: {file_info['insertions']}")
        print(f"   Deletions: {file_info['deletions']}")
        print(f"   Net Lines: {file_info['net_lines_changed']}")
        print(f"   Churn Rate: {file_info['churn_rate']:.2%}")
        print(f"   Contributors: {file_info['contributors']}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.utils <repo_path> [--summary-output OUTPUT_PATH]")
        sys.exit(1)

    repo_path = sys.argv[1]
    analyzer = RepositoryAnalyzer(repo_path)

    try:
        analyzer.analyze()
        print_analysis_report(analyzer)

        # Save summary if requested
        if len(sys.argv) > 3 and sys.argv[2] == "--summary-output":
            output_path = sys.argv[3]
            analyzer.export_summary_to_json(output_path)
            print(f"\nSummary exported to: {output_path}")

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
