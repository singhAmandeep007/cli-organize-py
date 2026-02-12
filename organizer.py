import os
import shutil
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(message)s')

def get_file_extension(filename):
    if not filename or filename == '.':
        return ""
    
    # Handle hidden files like .bashrc where the dot is not an extension separator
    if filename.startswith('.') and len(filename) > 1 and '.' not in filename[1:]:
        return ""
    
    parts = filename.split('.')
    if len(parts) > 1 and parts[-1]:
        return parts[-1]
    return ""

def create_directory(path):
    os.makedirs(path, exist_ok=True)

def move_file(source_path, destination_path):
    shutil.move(source_path, destination_path)

def dry_run_move(source_path, destination_path):
    logging.info(f"DRY RUN: Would move '{source_path}' to '{destination_path}'")

def organize_files():
    pass
