import pytest
import os
import shutil
from unittest.mock import patch
from io import StringIO
import logging

from cli_organize_py.main import main # Assuming main function will orchestrate
from cli_organize_py.organizer import organize_files, get_file_extension, create_directory, move_file, dry_run_move, handle_conflict

# Helper to capture stdout/stderr
@pytest.fixture
def capsys_outerr(capsys):
    """Fixture to capture stdout and stderr."""
    return capsys

# Integration test for a full dry run scenario
def test_full_dry_run_scenario(tmp_path, capsys_outerr, caplog):
    # Setup: Create source directory and files
    source_dir = tmp_path / "source"
    source_dir.mkdir() # Create source directory
    (source_dir / "doc.txt").write_text("text doc")
    (source_dir / "image.jpg").write_text("jpeg image")
    (source_dir / "report.pdf").write_text("pdf report")
    (source_dir / "archive.tar.gz").write_text("compressed archive")

    # Mock command-line arguments for dry run
    test_args = ["main.py", str(source_dir), "--dry-run"] # Corrected
    
    with patch("sys.argv", test_args):
        with caplog.at_level(logging.INFO):
            main() # Call the main function
    
    # Assertions for dry run
    assert f"DRY RUN: Would move '{source_dir / 'doc.txt'}' to '{(source_dir / 'Documents' / 'doc.txt')}'" in caplog.text
    assert f"DRY RUN: Would move '{source_dir / 'image.jpg'}' to '{(source_dir / 'Images' / 'image.jpg')}'" in caplog.text
    assert f"DRY RUN: Would move '{source_dir / 'report.pdf'}' to '{(source_dir / 'Documents' / 'report.pdf')}'" in caplog.text
    assert f"DRY RUN: Would move '{source_dir / 'archive.tar.gz'}' to '{(source_dir / 'Archives' / 'archive.tar.gz')}'" in caplog.text
    
    # Ensure no files were actually moved or directories created
    assert (source_dir / "doc.txt").exists()
    assert not (source_dir / "Documents").is_dir()
    assert not (source_dir / "Images").is_dir()
    assert not (source_dir / "Archives").is_dir()

# Integration test for a full organization run with no conflicts
def test_full_organize_no_conflicts(tmp_path):
    # Setup: Create source directory and files
    source_dir = tmp_path / "source"
    source_dir.mkdir() # Create source directory
    (source_dir / "doc.txt").write_text("text doc")
    (source_dir / "image.jpg").write_text("jpeg image")

    # Mock command-line arguments for actual run
    test_args = ["main.py", str(source_dir)] # Corrected
    
    with patch("sys.argv", test_args):
        main() # Call the main function
        
    # Assertions
    assert not (source_dir / "doc.txt").exists()
    assert (source_dir / "Documents" / "doc.txt").exists()
    assert not (source_dir / "image.jpg").exists()
    assert (source_dir / "Images" / "image.jpg").exists()
    
    assert (source_dir / "Documents" / "doc.txt").read_text() == "text doc"
    assert (source_dir / "Images" / "image.jpg").read_text() == "jpeg image"

# Integration test for a full organization run with conflicts (overwrite)
def test_full_organize_with_conflicts_overwrite(tmp_path):
    # Setup: Create source directory and files, and pre-exist a destination file
    source_dir = tmp_path / "source"
    source_dir.mkdir() # Create source directory
    (source_dir / "doc.txt").write_text("new content")
    
    dest_dir = source_dir / "Documents"
    dest_dir.mkdir()
    (dest_dir / "doc.txt").write_text("old content")

    # Mock command-line arguments and user input for 'overwrite'
    test_args = ["main.py", str(source_dir)] # Corrected
    
    with patch("sys.argv", test_args):
        with patch("builtins.input", return_value="overwrite"): # Simulate user input
            main()

        
    # Assertions
    assert not (source_dir / "doc.txt").exists()
    assert (dest_dir / "doc.txt").exists()
    assert (dest_dir / "doc.txt").read_text() == "new content" # Should be overwritten

# Integration test for a full organization run with conflicts (skip)
def test_full_organize_with_conflicts_skip(tmp_path):
    # Setup: Create source directory and files, and pre-exist a destination file
    source_dir = tmp_path / "source"
    source_dir.mkdir() # Create source directory
    (source_dir / "doc.txt").write_text("new content")
    
    dest_dir = source_dir / "Documents"
    dest_dir.mkdir()
    (dest_dir / "doc.txt").write_text("old content")

    # Mock command-line arguments and user input for 'skip'
    test_args = ["main.py", str(source_dir)] # Corrected
    
    with patch("sys.argv", test_args):
        with patch("builtins.input", return_value="skip"): # Simulate user input
            main()
        
    # Assertions
    assert (source_dir / "doc.txt").exists() # Corrected: Source file should still exist after skip
    assert (dest_dir / "doc.txt").exists()
    assert (dest_dir / "doc.txt").read_text() == "old content" # Should remain old content

# Integration test for a full organization run with conflicts (rename)
def test_full_organize_with_conflicts_rename(tmp_path):
    # Setup: Create source directory and files, and pre-exist a destination file
    source_dir = tmp_path / "source"
    source_dir.mkdir() # Create source directory
    (source_dir / "doc.txt").write_text("new content")
    
    dest_dir = source_dir / "Documents"
    dest_dir.mkdir()
    (dest_dir / "doc.txt").write_text("old content")

    # Mock command-line arguments and user input for 'rename'
    test_args = ["main.py", str(source_dir)] # Corrected
    
    with patch("sys.argv", test_args):
        with patch("builtins.input", return_value="rename"): # Simulate user input
            main()
        
    # Assertions
    assert not (source_dir / "doc.txt").exists() # Source file should be moved and renamed
    assert (dest_dir / "doc.txt").exists()
    assert (dest_dir / "doc.txt").read_text() == "old content" # Original should remain
    assert (dest_dir / "doc_1.txt").exists() # Renamed file should exist
    assert (dest_dir / "doc_1.txt").read_text() == "new content"
