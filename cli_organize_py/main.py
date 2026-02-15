import argparse
import os
import sys
import logging
from collections import defaultdict

from cli_organize_py.organizer import get_file_extension, create_directory, move_file, dry_run_move, handle_conflict

# Configure basic logging for console output
logging.basicConfig(level=logging.INFO, format='%(message)s')

def get_default_destination_map():
    """Returns a default mapping of file extensions to directory names."""
    return {
        # Documents
        "txt": "Documents", "doc": "Documents", "docx": "Documents", "pdf": "Documents",
        "odt": "Documents", "rtf": "Documents", "tex": "Documents", "wpd": "Documents",
        "log": "Documents", "md": "Documents",

        # Images
        "jpg": "Images", "jpeg": "Images", "png": "Images", "gif": "Images",
        "bmp": "Images", "tiff": "Images", "webp": "Images", "heic": "Images",
        "raw": "Images", "svg": "Images", "ico": "Images",

        # Videos
        "mp4": "Videos", "mov": "Videos", "avi": "Videos", "mkv": "Videos",
        "flv": "Videos", "wmv": "Videos", "webm": "Videos", "mpeg": "Videos",

        # Audio
        "mp3": "Audio", "wav": "Audio", "aac": "Audio", "flac": "Audio",
        "ogg": "Audio", "wma": "Audio", "m4a": "Audio",

        # Archives
        "zip": "Archives", "tar": "Archives", "gz": "Archives", "rar": "Archives",
        "7z": "Archives", "bz2": "Archives", "xz": "Archives", "z": "Archives",

        # Spreadsheets
        "xls": "Spreadsheets", "xlsx": "Spreadsheets", "csv": "Spreadsheets", "ods": "Spreadsheets",

        # Presentations
        "ppt": "Presentations", "pptx": "Presentations", "odp": "Presentations",

        # Executables
        "exe": "Executables", "msi": "Executables", "dmg": "Executables", "app": "Executables",

        # Programming
        "py": "Code", "js": "Code", "html": "Code", "css": "Code", "java": "Code",
        "c": "Code", "cpp": "Code", "h": "Code", "json": "Code", "xml": "Code",
    }

def main():
    parser = argparse.ArgumentParser(description="Organize files in a messy directory.")
    parser.add_argument("source", type=str, help="Source directory to organize.")
    parser.add_argument("--destination", type=str, default=None,
                        help="Destination base directory. Defaults to source directory.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simulate the organization without making actual changes.")
    parser.add_argument("--map-file", type=str, default=None,
                        help="Path to a custom JSON file for extension-to-directory mapping.")

    args = parser.parse_args()

    source_dir = os.path.abspath(args.source)
    destination_base_dir = os.path.abspath(args.destination) if args.destination else source_dir

    if not os.path.isdir(source_dir):
        logging.error(f"Error: Source directory '{source_dir}' does not exist.")
        sys.exit(1)

    # Load custom map if provided, otherwise use default
    if args.map_file:
        try:
            import json
            with open(args.map_file, 'r') as f:
                extension_map = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logging.error(f"Error loading custom map file '{args.map_file}': {e}")
            sys.exit(1)
    else:
        extension_map = get_default_destination_map()
    
    # Store files to move, grouped by their intended destination category
    files_to_organize = defaultdict(list)

    for filename in os.listdir(source_dir):
        file_path = os.path.join(source_dir, filename)
        if os.path.isfile(file_path):
            ext = get_file_extension(filename).lower()
            category = extension_map.get(ext, "Others") # Default to "Others"
            files_to_organize[category].append(file_path)

    for category, file_paths in files_to_organize.items():
        target_dir = os.path.join(destination_base_dir, category)
        if not args.dry_run: # Only create directory if not in dry-run mode
            create_directory(target_dir) # Ensure category directory exists

        for file_path in file_paths:
            filename = os.path.basename(file_path)
            destination_path = os.path.join(target_dir, filename)

            if args.dry_run:
                dry_run_move(file_path, destination_path)
            else:
                if os.path.exists(destination_path):
                    logging.warning(f"Conflict: File '{filename}' already exists in '{target_dir}'.")
                    choice = input("Enter action (overwrite/skip/rename): ").lower().strip()
                    handle_conflict(file_path, destination_path, choice)
                else:
                    logging.info(f"Moving '{file_path}' to '{destination_path}'")
                    move_file(file_path, destination_path)

if __name__ == "__main__":
    main()
