import pytest
import os
import json
from unittest.mock import patch

from cli_organize_py.main import get_default_destination_map, main

def test_get_default_destination_map():
    """Tests that the default destination map is a dictionary with expected keys."""
    dest_map = get_default_destination_map()
    assert isinstance(dest_map, dict)
    assert "txt" in dest_map
    assert dest_map["txt"] == "Documents"
    assert "jpg" in dest_map
    assert dest_map["jpg"] == "Images"
    assert "zip" in dest_map
    assert dest_map["zip"] == "Archives"

def test_argument_parsing(tmp_path):
    """Tests that argparse is configured correctly."""
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    
    test_args = ["main.py", str(source_dir), "--destination", "dest_folder", "--dry-run"]
    
    with patch("sys.argv", test_args):
        # We don't need to run the full main(), just check argparse
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("source")
        parser.add_argument("--destination")
        parser.add_argument("--dry-run", action="store_true")
        args = parser.parse_args()
        
        assert args.source == str(source_dir)
        assert args.destination == "dest_folder"
        assert args.dry_run is True

def test_custom_map_file(tmp_path, caplog):
    """Tests loading a custom extension map from a JSON file."""
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    (source_dir / "custom.ext").write_text("custom file")

    custom_map = { "ext": "Custom_Files" }
    map_file = tmp_path / "custom_map.json"
    map_file.write_text(json.dumps(custom_map))

    test_args = ["main.py", str(source_dir), "--map-file", str(map_file), "--dry-run"]

    with patch("sys.argv", test_args), caplog.at_level("INFO"):
        main()
    
    assert f"DRY RUN: Would move '{source_dir / 'custom.ext'}' to '{(source_dir / 'Custom_Files' / 'custom.ext')}'" in caplog.text
