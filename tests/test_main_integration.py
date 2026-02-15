"""Integration tests — full end-to-end organize runs."""

import logging
from unittest.mock import patch

import pytest

from cli_organize_py.main import main


class TestFullDryRun:
    def test_dry_run_no_changes(self, tmp_path, caplog):
        src = tmp_path / "src"
        src.mkdir()
        (src / "doc.txt").write_text("text")
        (src / "img.jpg").write_text("image")
        (src / "song.mp3").write_text("audio")
        (src / "data.csv").write_text("csv")

        with patch("sys.argv", ["organize", str(src), "--dry-run"]):
            with caplog.at_level(logging.INFO):
                main()

        # Files should still exist in source
        assert (src / "doc.txt").exists()
        assert (src / "img.jpg").exists()
        assert (src / "song.mp3").exists()

        # No category dirs should be created
        assert not (src / "Documents").exists()
        assert not (src / "Images").exists()


class TestFullOrganize:
    def test_no_conflicts(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "doc.txt").write_text("text")
        (src / "img.jpg").write_text("image")

        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest)]):
            main()

        assert not (src / "doc.txt").exists()
        assert (dest / "Documents" / "doc.txt").exists()
        assert not (src / "img.jpg").exists()
        assert (dest / "Images" / "img.jpg").exists()

    def test_conflict_skip(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "doc.txt").write_text("new")

        dest = tmp_path / "out"
        dest_docs = dest / "Documents"
        dest_docs.mkdir(parents=True)
        (dest_docs / "doc.txt").write_text("old")

        with patch("sys.argv", ["organize", str(src), "-d", str(dest)]):
            main()

        # Conflict: should skip — existing file unchanged, source remains
        assert (src / "doc.txt").exists()
        assert (dest_docs / "doc.txt").read_text() == "old"


class TestCopyMode:
    def test_copy_keeps_source(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "doc.txt").write_text("content")
        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest), "--no-move"]):
            main()

        assert (src / "doc.txt").exists()
        assert (dest / "Documents" / "doc.txt").exists()
        assert (dest / "Documents" / "doc.txt").read_text() == "content"


class TestIgnorePatterns:
    def test_ignore_skips_matching(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "keep.txt").write_text("k")
        (src / "skip.log").write_text("s")
        dest = tmp_path / "out"

        with patch(
            "sys.argv", ["organize", str(src), "-d", str(dest), "--ignore", "*.log"]
        ):
            main()

        assert (dest / "Documents" / "keep.txt").exists()
        # skip.log should still be in source (ignored)
        assert (src / "skip.log").exists()
        assert not (dest / "Documents" / "skip.log").exists()


class TestDotfiles:
    def test_dotfiles_skipped(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / ".bashrc").write_text("alias")
        (src / ".gitignore").write_text("*.pyc")
        (src / "file.txt").write_text("text")
        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest)]):
            main()

        # Dotfiles should remain in source
        assert (src / ".bashrc").exists()
        assert (src / ".gitignore").exists()
        # Regular file organized
        assert (dest / "Documents" / "file.txt").exists()


class TestSummaryOutput:
    def test_summary_printed(self, tmp_path, capsys):
        src = tmp_path / "src"
        src.mkdir()
        (src / "a.txt").write_text("t")
        (src / "b.jpg").write_text("j")
        dest = tmp_path / "out"

        with patch("sys.argv", ["organize", str(src), "-d", str(dest)]):
            main()

        captured = capsys.readouterr()
        assert "Organization Complete!" in captured.out
        assert "Documents" in captured.out
        assert "Images" in captured.out
        assert "Total" in captured.out
