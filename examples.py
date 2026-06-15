"""
Example usage of the Repository Mining Engine.

Demonstrates various analysis capabilities and report generation.
"""

import json
from pathlib import Path
from src.utils import RepositoryAnalyzer, print_analysis_report
from src.repository_mining import mine_repository


def example_basic_mining():
    """Example 1: Basic repository mining."""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Basic Repository Mining")
    print("=" * 80)

    try:
        # Analyze current directory
        results = mine_repository(".")

        print(f"\nRepository: {results.repository_path}")
        print(f"Total commits: {results.commit_frequency.total_commits}")
        print(f"Total authors: {results.total_authors}")
        print(f"Total files modified: {results.total_files_modified}")
        print(f"Analysis period: {results.analysis_period_days} days")

    except ValueError as e:
        print(f"Note: {e}")
        print("(This example requires analyzing an actual git repository)")


def example_using_analyzer():
    """Example 2: Using RepositoryAnalyzer for formatted reporting."""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Formatted Analysis Report")
    print("=" * 80)

    try:
        analyzer = RepositoryAnalyzer(".")
        analyzer.analyze()
        print_analysis_report(analyzer)

    except ValueError as e:
        print(f"Note: {e}")
        print("(This example requires analyzing an actual git repository)")


def example_top_contributors():
    """Example 3: Get top contributors."""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Top Contributors")
    print("=" * 80)

    try:
        analyzer = RepositoryAnalyzer(".")
        analyzer.analyze()

        contributors = analyzer.get_top_contributors(limit=5)
        print("\nTop 5 Contributors by Commit Count:\n")

        for i, author in enumerate(contributors, 1):
            print(f"{i}. {author['name']} ({author['email']})")
            print(f"   • Commits: {author['commits']}")
            print(f"   • Files modified: {author['files_modified']}")
            print(f"   • Lines added: {author['insertions']}")
            print(f"   • Lines deleted: {author['deletions']}")
            print()

    except ValueError as e:
        print(f"Note: {e}")


def example_file_analysis():
    """Example 4: Analyze most changed files."""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Most Changed Files")
    print("=" * 80)

    try:
        analyzer = RepositoryAnalyzer(".")
        analyzer.analyze()

        files = analyzer.get_most_changed_files(limit=5)
        print("\nTop 5 Most Changed Files:\n")

        for i, file_info in enumerate(files, 1):
            print(f"{i}. {file_info['file_path']}")
            print(f"   • Total commits: {file_info['commits']}")
            print(f"   • Lines added: {file_info['insertions']}")
            print(f"   • Lines deleted: {file_info['deletions']}")
            print(f"   • Churn rate: {file_info['churn_rate']:.1%}")
            print(f"   • Contributors: {file_info['contributors']}")
            print()

    except ValueError as e:
        print(f"Note: {e}")


def example_author_stats():
    """Example 5: Get statistics for a specific author."""
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Individual Author Statistics")
    print("=" * 80)

    try:
        analyzer = RepositoryAnalyzer(".")
        analyzer.analyze()

        # Get the first author if available
        if analyzer.results.authors:
            first_author_email = list(analyzer.results.authors.keys())[0]
            stats = analyzer.get_author_stats(first_author_email)

            if stats:
                print(f"\nAuthor: {stats['name']}")
                print(f"Email: {stats['email']}")
                print(f"Total commits: {stats['commits']}")
                print(f"Files modified: {stats['files_modified']}")
                print(f"Lines added: {stats['insertions']}")
                print(f"Lines deleted: {stats['deletions']}")
                print(f"Net lines changed: {stats['net_lines_changed']}")
                if stats['first_commit']:
                    print(f"First commit: {stats['first_commit']}")
                if stats['last_commit']:
                    print(f"Last commit: {stats['last_commit']}")
        else:
            print("No authors found in repository")

    except ValueError as e:
        print(f"Note: {e}")


def example_export_results():
    """Example 6: Export results to JSON."""
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Export Results")
    print("=" * 80)

    try:
        analyzer = RepositoryAnalyzer(".")
        analyzer.analyze()

        # Create output directory if it doesn't exist
        output_dir = Path("mining_results")
        output_dir.mkdir(exist_ok=True)

        # Export full results
        full_results_path = output_dir / "full_results.json"
        analyzer.export_to_json(str(full_results_path))
        print(f"Full results exported to: {full_results_path}")

        # Export summary
        summary_path = output_dir / "summary.json"
        analyzer.export_summary_to_json(str(summary_path))
        print(f"Summary exported to: {summary_path}")

    except ValueError as e:
        print(f"Note: {e}")
    except Exception as e:
        print(f"Error during export: {e}")


def example_commit_frequency():
    """Example 7: Analyze commit frequency patterns."""
    print("\n" + "=" * 80)
    print("EXAMPLE 7: Commit Frequency Analysis")
    print("=" * 80)

    try:
        results = mine_repository(".")

        print(f"\nTotal commits: {results.commit_frequency.total_commits}")
        print(f"Average commits per day: {results.commit_frequency.average_commits_per_day:.2f}")
        print(f"Active days: {results.commit_frequency.active_days}")

        print("\nCommits per author:")
        for email, count in sorted(
            results.commit_frequency.commits_per_author.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            author_name = results.authors[email].name if email in results.authors else "Unknown"
            print(f"  • {author_name}: {count} commits")

        # Show last 7 days of activity
        print("\nRecent commits by date (last 7 days):")
        dates = sorted(results.commit_frequency.commits_by_date.items(), reverse=True)[:7]
        for date, count in dates:
            print(f"  • {date}: {count} commits")

    except ValueError as e:
        print(f"Note: {e}")


def example_recent_commits():
    """Example 8: Display recent commits."""
    print("\n" + "=" * 80)
    print("EXAMPLE 8: Recent Commits")
    print("=" * 80)

    try:
        results = mine_repository(".")

        print(f"\nLast {len(results.recent_commits)} commits:\n")

        for i, commit in enumerate(results.recent_commits[:10], 1):
            print(f"{i}. {commit.commit_hash} - {commit.author_name}")
            print(f"   Date: {commit.timestamp}")
            print(f"   Message: {commit.message[:60]}...")
            print(f"   Changes: {commit.files_changed} files, "
                  f"+{commit.insertions} -{commit.deletions}")
            print()

    except ValueError as e:
        print(f"Note: {e}")


def run_all_examples():
    """Run all examples."""
    print("\n" + "#" * 80)
    print("# Repository Mining Engine - Usage Examples")
    print("#" * 80)

    example_basic_mining()
    example_using_analyzer()
    example_top_contributors()
    example_file_analysis()
    example_author_stats()
    example_commit_frequency()
    example_recent_commits()
    example_export_results()

    print("\n" + "#" * 80)
    print("# Examples completed!")
    print("#" * 80)


if __name__ == "__main__":
    run_all_examples()
