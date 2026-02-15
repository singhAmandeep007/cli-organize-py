import pytest
import os
import logging # Added for testing logging output
from cli_organize_py.organizer import get_file_extension, create_directory, move_file, dry_run_move, handle_conflict # Added handle_conflict

# Existing tests for get_file_extension...
def test_get_file_extension_basic():
    assert get_file_extension("image.jpg") == "jpg"
    assert get_file_extension("document.pdf") == "pdf"
    assert get_file_extension("archive.tar.gz") == "gz" # Expected behavior for multi-part extensions

def test_get_file_extension_no_extension():
    assert get_file_extension("filename_no_extension") == ""

def test_get_file_extension_hidden_file():
    assert get_file_extension(".bashrc") == "" # Hidden files without explicit extension should return empty
    assert get_file_extension(".config.tar.gz") == "gz"

def test_get_file_extension_empty_string():
    assert get_file_extension("") == ""

def test_get_file_extension_only_dot():
    assert get_file_extension(".") == ""

def test_get_file_extension_multiple_dots_no_extension():
    assert get_file_extension("file.name.noextension") == "noextension" # Last part is extension

# Existing tests for create_directory
def test_create_directory_new_dir(tmp_path):
    new_dir = tmp_path / "new_folder"
    create_directory(new_dir)
    assert new_dir.is_dir()

def test_create_directory_existing_dir(tmp_path):
    existing_dir = tmp_path / "existing_folder"
    existing_dir.mkdir()
    create_directory(existing_dir) # Should not raise error
    assert existing_dir.is_dir()

def test_create_directory_nested_dir(tmp_path):
    nested_dir = tmp_path / "parent" / "child"
    create_directory(nested_dir)
    assert nested_dir.is_dir()

# Existing tests for move_file
def test_move_file_successful(tmp_path):
    source_dir = tmp_path / "source"
    destination_dir = tmp_path / "destination"
    source_dir.mkdir()
    destination_dir.mkdir()

    source_file = source_dir / "test_file.txt"
    source_file.write_text("hello")

    dest_file = destination_dir / "test_file.txt"

    move_file(str(source_file), str(dest_file))

    assert not source_file.exists()
    assert dest_file.exists()
    assert dest_file.read_text() == "hello"

def test_move_file_overwrites_existing(tmp_path):
    source_dir = tmp_path / "source"
    destination_dir = tmp_path / "destination"
    source_dir.mkdir()
    destination_dir.mkdir()

    source_file = source_dir / "test_file.txt"
    source_file.write_text("new content")

    dest_file = destination_dir / "test_file.txt"
    dest_file.write_text("old content")

    move_file(str(source_file), str(dest_file))

    assert not source_file.exists()
    assert dest_file.exists()
    assert dest_file.read_text() == "new content"

# Existing tests for dry_run_move
def test_dry_run_move_logs_action(tmp_path, caplog):
    source_file = tmp_path / "test.txt"
    source_file.write_text("content")
    destination_path = tmp_path / "dest" / "test.txt"

    with caplog.at_level(logging.INFO):
        dry_run_move(str(source_file), str(destination_path))
    
    assert f"DRY RUN: Would move '{source_file}' to '{destination_path}'" in caplog.text
    assert source_file.exists() # File should not be moved
    assert not destination_path.exists() # Destination should not be created or have the file

# New tests for handle_conflict
def test_handle_conflict_overwrite(tmp_path):
    source_file = tmp_path / "source.txt"
    source_file.write_text("new")
    dest_file = tmp_path / "dest.txt"
    dest_file.write_text("old")

    handle_conflict(str(source_file), str(dest_file), "overwrite")

    assert not source_file.exists()
    assert dest_file.exists()
    assert dest_file.read_text() == "new"

def test_handle_conflict_skip(tmp_path):
    source_file = tmp_path / "source.txt"
    source_file.write_text("new")
    dest_file = tmp_path / "dest.txt"
    dest_file.write_text("old")

    handle_conflict(str(source_file), str(dest_file), "skip")

    assert source_file.exists()
    assert dest_file.exists()
    assert dest_file.read_text() == "old"

def test_handle_conflict_rename(tmp_path):
    source_file = tmp_path / "source.txt"
    source_file.write_text("new")
    dest_file = tmp_path / "dest.txt"
    dest_file.write_text("old")

    handle_conflict(str(source_file), str(dest_file), "rename")

    assert not source_file.exists()
    assert dest_file.exists()
    assert dest_file.read_text() == "old"
    assert (tmp_path / "source_1.txt").exists()
    assert (tmp_path / "source_1.txt").read_text() == "new"

def test_handle_conflict_invalid_choice(tmp_path):
    source_file = tmp_path / "source.txt"
    source_file.write_text("new")
    dest_file = tmp_path / "dest.txt"
    dest_file.write_text("old")

    handle_conflict(str(source_file), str(dest_file), "invalid_choice")

    assert source_file.exists() # Should default to skip, so source remains
    assert dest_file.exists()
    assert dest_file.read_text() == "old"


