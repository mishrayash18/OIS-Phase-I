# Quick Start Guide - Repository Mining Engine

## 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Analyze a Repository
```python
from repository_mining import mine_repository

results = mine_repository("/path/to/your/repo")
print(f"Total commits: {results.commit_frequency.total_commits}")
print(f"Total authors: {results.total_authors}")
```

### 3. Generate a Report
```bash
python utils.py /path/to/your/repo
```

## Common Use Cases

### Get Top Contributors
```python
from utils import RepositoryAnalyzer

analyzer = RepositoryAnalyzer("/path/to/repo")
analyzer.analyze()

top_contributors = analyzer.get_top_contributors(limit=5)
for contrib in top_contributors:
    print(f"{contrib['name']}: {contrib['commits']} commits")
```

### Find Most Changed Files
```python
analyzer = RepositoryAnalyzer("/path/to/repo")
analyzer.analyze()

files = analyzer.get_most_changed_files(limit=10)
for file_info in files:
    print(f"{file_info['file_path']}: {file_info['churn_rate']:.1%} churn")
```

### Export Results to JSON
```python
analyzer = RepositoryAnalyzer("/path/to/repo")
analyzer.analyze()
analyzer.export_to_json("full_results.json")
analyzer.export_summary_to_json("summary.json")
```

### Track Specific Author
```python
analyzer = RepositoryAnalyzer("/path/to/repo")
analyzer.analyze()

stats = analyzer.get_author_stats("developer@company.com")
if stats:
    print(f"Commits: {stats['commits']}")
    print(f"Lines added: {stats['insertions']}")
    print(f"Lines deleted: {stats['deletions']}")
```

## Command Line Usage

### Basic Analysis
```bash
python repository_mining.py /path/to/repo
```

### Limit to Last N Commits
```bash
python repository_mining.py /path/to/repo 100
```

### Generate Formatted Report
```bash
python utils.py /path/to/repo
```

### Save Summary to File
```bash
python utils.py /path/to/repo --summary-output summary.json
```

### Run Examples
```bash
python examples.py
```

## Running Tests

### All Tests
```bash
pytest test_repository_mining.py -v
```

### Specific Test Class
```bash
pytest test_repository_mining.py::TestModelsValidation -v
```

### With Coverage
```bash
pytest test_repository_mining.py --cov=. --cov-report=html
```

## Data Access Patterns

### Access Commit Metrics
```python
results = mine_repository(".")

# Total commits by author
for email, count in results.commit_frequency.commits_per_author.items():
    print(f"{email}: {count}")

# Commits by date
for date, count in results.commit_frequency.commits_by_date.items():
    print(f"{date}: {count} commits")
```

### Access Author Data
```python
for email, author in results.authors.items():
    print(f"{author.name}: {author.commit_count} commits, +{author.total_insertions} -{author.total_deletions}")
```

### Access File Changes
```python
for file_path, metrics in results.file_changes.items():
    print(f"{file_path}:")
    print(f"  Commits: {metrics.commit_count}")
    print(f"  Churn: {metrics.churn_rate:.2%}")
    print(f"  Contributors: {len(metrics.contributors)}")
```

### Recent Commits
```python
for commit in results.recent_commits[:5]:
    print(f"{commit.commit_hash} - {commit.author_name}")
    print(f"  {commit.message}")
```

## Tips & Tricks

### Analyze Only Recent Commits
```python
# Analyze last 500 commits
results = mine_repository("/path/to/repo", max_commits=500)
```

### Skip Merge Commits
```python
# Analysis will skip merge commits by default
results = mine_repository("/path/to/repo")

# Include merge commits
results = mine_repository("/path/to/repo", skip_merge_commits=False)
```

### Handle Large Repositories
```python
# For very large repos, limit commits and skip merges
results = mine_repository("/path/to/repo", max_commits=1000, skip_merge_commits=True)
```

### Export for Analysis
```python
analyzer = RepositoryAnalyzer("/path/to/repo")
analyzer.analyze()

# Export full results
analyzer.export_to_json("full.json")

# Export just summary with top contributors
analyzer.export_summary_to_json("summary.json")
```

## Troubleshooting

### "Invalid git repository"
- Ensure path points to a git repository with `.git` directory
- Check path exists and is readable

### "No commits found"
- Repository exists but has no commits
- Ensure you're analyzing the correct branch (currently only analyzes default branch)

### Performance Issues
- Use `max_commits` parameter to limit analysis scope
- Set `skip_merge_commits=True` for faster analysis
- Consider analyzing recent history instead of entire repository

## Output Structure

All results are Pydantic models with:
- **Type safety**: Full type hints and validation
- **JSON serialization**: Export to JSON via `.model_dump_json()`
- **Dictionary access**: Convert to dict via `.model_dump()`
- **Immutable**: Models are frozen and safe for sharing

## Next Steps

- Review [README.md](README.md) for full documentation
- Check [examples.py](examples.py) for more usage patterns
- Explore [test_repository_mining.py](test_repository_mining.py) for test examples
- Read the models in [models.py](models.py) for data structure details
