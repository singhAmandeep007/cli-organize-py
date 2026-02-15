"""Core organizer utilities — file operations, extension parsing, conflict handling."""

import os
import shutil
import fnmatch
import logging

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def get_file_extension(filename: str) -> str:
    """Return the extension of a file (without the leading dot).

    Returns '' for dotfiles, empty strings, and files with no extension.
    """
    if not filename or filename == ".":
        return ""
    if filename.startswith(".") and "." not in filename[1:]:
        return ""
    parts = filename.rsplit(".", 1)
    if len(parts) == 2 and parts[1]:
        return parts[1]
    return ""


def create_directory(path: str) -> None:
    """Create a directory (and parents) if it doesn't exist."""
    os.makedirs(path, exist_ok=True)


def move_file(source: str, destination: str) -> None:
    """Move a file from source to destination."""
    shutil.move(source, destination)


def copy_file(source: str, destination: str) -> None:
    """Copy a file from source to destination."""
    shutil.copy2(source, destination)


def dry_run_move(source: str, destination: str) -> None:
    """Log what would happen without making changes."""
    src_name = os.path.basename(source)
    dest_dir = os.path.basename(os.path.dirname(destination))
    logger.info("[DRY RUN] Would move '%s' -> '%s/%s'", src_name, dest_dir, src_name)


def is_ignored(filename: str, patterns: list[str]) -> bool:
    """Check if a filename matches any of the ignore glob patterns."""
    for pattern in patterns:
        if fnmatch.fnmatch(filename, pattern):
            return True
    return False


def format_size(size_bytes: int) -> str:
    """Format a byte count into a human-readable string."""
    if size_bytes >= 1024**3:
        return f"{size_bytes / (1024 ** 3):.1f} GB"
    elif size_bytes >= 1024**2:
        return f"{size_bytes / (1024 ** 2):.1f} MB"
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes} B"
