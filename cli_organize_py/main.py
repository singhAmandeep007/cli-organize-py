"""CLI entry point for cli-organize-py."""

import argparse
import json
import os
import sys
import logging
from collections import defaultdict

from cli_organize_py.organizer import (
    get_file_extension,
    create_directory,
    move_file,
    copy_file,
    dry_run_move,
    is_ignored,
    format_size,
)

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def get_default_destination_map() -> dict[str, str]:
    """Return the standard 10-category extension mapping per STANDARD.md."""
    return {
        # Documents
        "txt": "Documents",
        "doc": "Documents",
        "docx": "Documents",
        "pdf": "Documents",
        "odt": "Documents",
        "rtf": "Documents",
        "tex": "Documents",
        "wpd": "Documents",
        "log": "Documents",
        "md": "Documents",
        # Images
        "jpg": "Images",
        "jpeg": "Images",
        "png": "Images",
        "gif": "Images",
        "bmp": "Images",
        "tiff": "Images",
        "webp": "Images",
        "heic": "Images",
        "raw": "Images",
        "svg": "Images",
        "ico": "Images",
        # Videos
        "mp4": "Videos",
        "mov": "Videos",
        "avi": "Videos",
        "mkv": "Videos",
        "flv": "Videos",
        "wmv": "Videos",
        "webm": "Videos",
        "mpeg": "Videos",
        # Audio
        "mp3": "Audio",
        "wav": "Audio",
        "aac": "Audio",
        "flac": "Audio",
        "ogg": "Audio",
        "wma": "Audio",
        "m4a": "Audio",
        # Archives
        "zip": "Archives",
        "tar": "Archives",
        "gz": "Archives",
        "rar": "Archives",
        "7z": "Archives",
        "bz2": "Archives",
        "xz": "Archives",
        "z": "Archives",
        # Spreadsheets
        "xls": "Spreadsheets",
        "xlsx": "Spreadsheets",
        "csv": "Spreadsheets",
        "ods": "Spreadsheets",
        # Presentations
        "ppt": "Presentations",
        "pptx": "Presentations",
        "odp": "Presentations",
        # Executables
        "exe": "Executables",
        "msi": "Executables",
        "dmg": "Executables",
        "app": "Executables",
        # Code
        "py": "Code",
        "js": "Code",
        "html": "Code",
        "css": "Code",
        "java": "Code",
        "c": "Code",
        "cpp": "Code",
        "h": "Code",
        "go": "Code",
        "json": "Code",
        "xml": "Code",
        "rs": "Code",
        "ts": "Code",
        "rb": "Code",
    }


def load_map_file(path: str) -> dict[str, str]:
    """Load a custom category map from JSON.

    Expected format: {"CategoryName": ["ext1", "ext2"], ...}
    Returns a flat extension -> category dict.
    """
    with open(path) as f:
        raw = json.load(f)

    flat = {}
    for category, extensions in raw.items():
        if isinstance(extensions, list):
            for ext in extensions:
                flat[ext.lower()] = category
        else:
            # Support flat format too: {"ext": "Category"}
            flat[category.lower()] = extensions
    return flat


def generate_summary(
    category_counts: dict[str, int], category_sizes: dict[str, int], action: str
) -> str:
    """Generate an ASCII summary table."""
    lines = []
    lines.append("Organization Complete!\n")

    # Calculate column widths
    max_cat = max((len(c) for c in category_counts), default=len("Category"))
    max_cat = max(max_cat, len("Category"), len("Total"))
    max_files = max(
        (len(str(v)) for v in category_counts.values()), default=len("Files")
    )
    max_files = max(max_files, len("Files"))

    total_files = sum(category_counts.values())
    total_size = sum(category_sizes.values())

    size_strs = {c: format_size(category_sizes.get(c, 0)) for c in category_counts}
    size_strs["Total"] = format_size(total_size)
    max_size = max((len(s) for s in size_strs.values()), default=len("Size"))
    max_size = max(max_size, len("Size"))
    max_files = max(max_files, len(str(total_files)))

    sep = f"+-{'-' * max_cat}-+-{'-' * max_files}-+-{'-' * max_size}-+"
    lines.append(sep)
    lines.append(
        f"| {'Category':<{max_cat}} | {'Files':<{max_files}} | {'Size':<{max_size}} |"
    )
    lines.append(sep)

    for cat in sorted(category_counts.keys()):
        lines.append(
            f"| {cat:<{max_cat}} | {category_counts[cat]:<{max_files}} | {size_strs[cat]:<{max_size}} |"
        )

    lines.append(sep)
    lines.append(
        f"| {'Total':<{max_cat}} | {total_files:<{max_files}} | {size_strs['Total']:<{max_size}} |"
    )
    lines.append(sep)

    lines.append(
        f"\nSuccessfully {action} {total_files} files into {len(category_counts)} categories."
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        prog="organize",
        description="Organize files in a directory by sorting them into category-based sub-folders.",
    )
    parser.add_argument("source", help="Source directory to organize.")
    parser.add_argument(
        "-d",
        "--destination",
        default=None,
        help="Output base directory (defaults to source directory).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the organization without making changes.",
    )
    parser.add_argument(
        "--move",
        default=True,
        action=argparse.BooleanOptionalAction,
        help="Move files (use --no-move to copy instead). Default: move.",
    )
    parser.add_argument(
        "--ignore",
        nargs="*",
        default=[],
        help="Glob patterns to exclude (e.g., '*.log' 'temp_*').",
    )
    parser.add_argument(
        "--map-file",
        default=None,
        help="Path to a custom JSON category-mapping file.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print detailed per-file actions.",
    )

    args = parser.parse_args()

    source_dir = os.path.abspath(args.source)
    destination_dir = (
        os.path.abspath(args.destination) if args.destination else source_dir
    )

    if not os.path.isdir(source_dir):
        logger.error("Error: Source directory '%s' does not exist.", source_dir)
        sys.exit(1)

    # Load extension map
    if args.map_file:
        try:
            extension_map = load_map_file(args.map_file)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error("Error loading map file '%s': %s", args.map_file, e)
            sys.exit(1)
    else:
        extension_map = get_default_destination_map()

    # Scan and categorize files
    files_to_organize: dict[str, list[str]] = defaultdict(list)

    for filename in os.listdir(source_dir):
        file_path = os.path.join(source_dir, filename)
        if not os.path.isfile(file_path):
            continue
        # Skip dotfiles
        if filename.startswith("."):
            continue
        # Check ignore patterns
        if is_ignored(filename, args.ignore):
            if args.verbose:
                logger.info("Ignoring '%s'", filename)
            continue

        ext = get_file_extension(filename).lower()
        category = extension_map.get(ext, "Others")
        files_to_organize[category].append(file_path)

    if not files_to_organize:
        print("No organizable files found.")
        sys.exit(0)

    # Track stats
    category_counts: dict[str, int] = defaultdict(int)
    category_sizes: dict[str, int] = defaultdict(int)
    action_word = "moved" if args.move else "copied"

    for category, file_paths in files_to_organize.items():
        target_dir = os.path.join(destination_dir, category)

        if not args.dry_run:
            create_directory(target_dir)

        for file_path in file_paths:
            filename = os.path.basename(file_path)
            dest_path = os.path.join(target_dir, filename)
            file_size = os.path.getsize(file_path)

            # Conflict: skip and warn
            if not args.dry_run and os.path.exists(dest_path):
                if args.verbose or args.dry_run:
                    logger.info(
                        "Skipping '%s' (conflict: file already exists in %s)",
                        filename,
                        category,
                    )
                continue

            if args.dry_run:
                dry_run_move(file_path, dest_path)
            else:
                if args.verbose:
                    verb = "Moving" if args.move else "Copying"
                    logger.info(
                        "%s '%s' -> '%s/%s'", verb, filename, category, filename
                    )

                if args.move:
                    move_file(file_path, dest_path)
                else:
                    copy_file(file_path, dest_path)

            category_counts[category] += 1
            category_sizes[category] += file_size

    print(generate_summary(dict(category_counts), dict(category_sizes), action_word))


if __name__ == "__main__":
    main()
