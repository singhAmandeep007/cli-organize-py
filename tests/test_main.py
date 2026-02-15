"""Unit tests for main.py — argument parsing, default map, map file loading."""

import json
import pytest
from unittest.mock import patch

from cli_organize_py.main import get_default_destination_map, load_map_file, main


class TestGetDefaultDestinationMap:
    def test_is_dict(self):
        m = get_default_destination_map()
        assert isinstance(m, dict)

    def test_standard_mappings(self):
        m = get_default_destination_map()
        assert m["txt"] == "Documents"
        assert m["jpg"] == "Images"
        assert m["mp4"] == "Videos"
        assert m["mp3"] == "Audio"
        assert m["zip"] == "Archives"
        assert m["csv"] == "Spreadsheets"
        assert m["pptx"] == "Presentations"
        assert m["dmg"] == "Executables"
        assert m["go"] == "Code"
        assert m["rs"] == "Code"
        assert m["ts"] == "Code"

    def test_all_10_categories(self):
        m = get_default_destination_map()
        categories = set(m.values())
        expected = {
            "Documents",
            "Images",
            "Videos",
            "Audio",
            "Archives",
            "Spreadsheets",
            "Presentations",
            "Executables",
            "Code",
        }
        assert expected == categories


class TestLoadMapFile:
    def test_valid(self, tmp_path):
        data = {"MyDocs": ["md", "txt"], "Scripts": ["sh"]}
        f = tmp_path / "map.json"
        f.write_text(json.dumps(data))
        result = load_map_file(str(f))
        assert result["md"] == "MyDocs"
        assert result["sh"] == "Scripts"

    def test_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_map_file("/tmp/nonexistent_map_99999.json")


class TestArgumentParsing:
    def test_basic_args(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "test.txt").write_text("hi")

        with patch("sys.argv", ["organize", str(src), "--dry-run", "-v"]):
            main()  # should not raise

    def test_destination_flag(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "file.jpg").write_text("img")
        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest), "--dry-run"]):
            main()

    def test_custom_map(self, tmp_path, caplog):
        import logging

        src = tmp_path / "src"
        src.mkdir()
        (src / "custom.xyz").write_text("x")

        data = {"Custom": ["xyz"]}
        mf = tmp_path / "map.json"
        mf.write_text(json.dumps(data))

        with patch(
            "sys.argv", ["organize", str(src), "--map-file", str(mf), "--dry-run"]
        ):
            with caplog.at_level(logging.INFO):
                main()

        assert "custom.xyz" in caplog.text

    def test_no_move_flag(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "doc.txt").write_text("text")
        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest), "--no-move"]):
            main()

        # Source should still exist (copy mode)
        assert (src / "doc.txt").exists()
        assert (dest / "Documents" / "doc.txt").exists()

    def test_ignore_flag(self, tmp_path, caplog):
        import logging

        src = tmp_path / "src"
        src.mkdir()
        (src / "keep.txt").write_text("k")
        (src / "skip.log").write_text("s")

        with patch(
            "sys.argv", ["organize", str(src), "--ignore", "*.log", "--dry-run", "-v"]
        ):
            with caplog.at_level(logging.INFO):
                main()

        assert "keep.txt" in caplog.text
        assert "Ignoring 'skip.log'" in caplog.text
