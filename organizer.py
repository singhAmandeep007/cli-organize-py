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

def handle_conflict(source_path, destination_path, user_choice):
    if user_choice == "overwrite":
        logging.info(f"Overwriting '{destination_path}' with '{source_path}'")
        shutil.move(source_path, destination_path)
    elif user_choice == "skip":
        logging.info(f"Skipping '{source_path}'. Keeping existing file at '{destination_path}'.")
        # Do not remove the source file, it's considered skipped and remains in source for now
    elif user_choice == "rename":
        # Determine the directory of the original destination_path
        destination_dir = os.path.dirname(destination_path)
        original_filename = os.path.basename(source_path) # Use original filename for renaming base
        base, ext = os.path.splitext(original_filename)
        
        i = 1
        new_filename = f"{base}_{i}{ext}"
        new_destination_path = os.path.join(destination_dir, new_filename)
        
        while os.path.exists(new_destination_path):
            i += 1
            new_filename = f"{base}_{i}{ext}"
            new_destination_path = os.path.join(destination_dir, new_filename)
            
        logging.info(f"Renaming '{source_path}' to '{new_destination_path}'")
        shutil.move(source_path, new_destination_path)
    else:
        logging.warning(f"Invalid user choice for conflict: {user_choice}. Skipping '{source_path}'.")
        # Do not remove the source file, it's considered skipped and remains in source for now

def organize_files():
    pass
