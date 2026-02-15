# cli-organize-py

A CLI file organizer written in **Python** using [argparse](https://docs.python.org/3/library/argparse.html). Sorts files in a directory into category-based sub-folders by extension.

Part of the [cli-organize](https://github.com/<your-username>/cli-organize) multi-language collection.

## Prerequisites

- [Python](https://www.python.org/downloads/) 3.11+
- [Poetry](https://python-poetry.org/docs/#installation)

## Installation

```bash
# Install dependencies
poetry install

# The CLI is available as 'organize' via poetry
poetry run organize --help
```

## Usage

```bash
# Organize a directory in-place
poetry run organize ./messy-folder

# Organize into a separate output directory
poetry run organize ./messy-folder -d ./organized

# Dry run (no changes made)
poetry run organize ./messy-folder --dry-run

# Copy instead of move
poetry run organize ./messy-folder -d ./output --no-move

# Verbose output
poetry run organize ./messy-folder -d ./output -v

# Ignore specific patterns
poetry run organize ./messy-folder --ignore "*.log" "temp_*"

# Use a custom category mapping
poetry run organize ./messy-folder --map-file custom_map.json
```

### All Flags

| Flag | Short | Default | Description |
|---|---|---|---|
| `--destination` | `-d` | source dir | Output base directory |
| `--dry-run` | | `false` | Simulate without changes |
| `--move` / `--no-move` | | `true` | Move files (--no-move = copy) |
| `--ignore` | | `[]` | Glob patterns to exclude |
| `--map-file` | | | Custom JSON category map |
| `--verbose` | `-v` | `false` | Detailed per-file output |

### Custom Map File Format

```json
{
  "MyDocuments": ["txt", "md", "pdf"],
  "Scripts": ["sh", "bash", "zsh"],
  "Data": ["csv", "json", "xml"]
}
```

## Testing

```bash
poetry run pytest -v
```

## Standard Compliance

This implementation follows the [cli-organize STANDARD.md](../STANDARD.md) specification.
