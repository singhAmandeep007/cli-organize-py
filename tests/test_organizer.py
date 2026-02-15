"""Unit tests for organizer.py utilities."""

import logging
import os

import pytest

from cli_organize_py.organizer import (
    copy_file,
    create_directory,
    dry_run_move,
    format_size,
    get_file_extension,
    is_ignored,
    move_file,
)


# ── get_file_extension ──────────────────────────────────────────────────────


class TestGetFileExtension:
    def test_basic(self):
        assert get_file_extension("image.jpg") == "jpg"
        assert get_file_extension("document.pdf") == "pdf"

    def test_multi_dot(self):
        assert get_file_extension("archive.tar.gz") == "gz"

    def test_no_extension(self):
        assert get_file_extension("filename") == ""

    def test_hidden_file(self):
        assert get_file_extension(".bashrc") == ""
        assert get_file_extension(".gitignore") == ""

    def test_hidden_with_ext(self):
        assert get_file_extension(".config.tar.gz") == "gz"

    def test_empty(self):
        assert get_file_extension("") == ""

    def test_dot_only(self):
        assert get_file_extension(".") == ""


# ── create_directory ─────────────────────────────────────────────────────────


class TestCreateDirectory:
    def test_new(self, tmp_path):
        d = tmp_path / "new"
        create_directory(str(d))
        assert d.is_dir()

    def test_existing(self, tmp_path):
        d = tmp_path / "existing"
        d.mkdir()
        create_directory(str(d))  # should not raise
        assert d.is_dir()

    def test_nested(self, tmp_path):
        d = tmp_path / "a" / "b" / "c"
        create_directory(str(d))
        assert d.is_dir()


# ── move_file ────────────────────────────────────────────────────────────────


class TestMoveFile:
    def test_move(self, tmp_path):
        src = tmp_path / "src.txt"
        dst = tmp_path / "dst.txt"
        src.write_text("hello")
        move_file(str(src), str(dst))
        assert not src.exists()
        assert dst.read_text() == "hello"


# ── copy_file ────────────────────────────────────────────────────────────────


class TestCopyFile:
    def test_copy(self, tmp_path):
        src = tmp_path / "src.txt"
        dst = tmp_path / "dst.txt"
        src.write_text("data")
        copy_file(str(src), str(dst))
        assert src.exists()  # original remains
        assert dst.read_text() == "data"


# ── dry_run_move ─────────────────────────────────────────────────────────────


class TestDryRunMove:
    def test_logs(self, tmp_path, caplog):
        src = tmp_path / "test.txt"
        dst = tmp_path / "dest" / "test.txt"
        src.write_text("x")
        with caplog.at_level(logging.INFO):
            dry_run_move(str(src), str(dst))
        assert "[DRY RUN]" in caplog.text
        assert src.exists()


# ── is_ignored ───────────────────────────────────────────────────────────────


class TestIsIgnored:
    def test_matches(self):
        assert is_ignored("app.log", ["*.log"])
        assert is_ignored("temp_data.txt", ["temp_*"])

    def test_no_match(self):
        assert not is_ignored("document.txt", ["*.log"])

    def test_empty_patterns(self):
        assert not is_ignored("anything.txt", [])


# ── format_size ──────────────────────────────────────────────────────────────


class TestFormatSize:
    def test_bytes(self):
        assert format_size(500) == "500 B"

    def test_kb(self):
        assert format_size(1024) == "1.0 KB"

    def test_mb(self):
        assert format_size(1048576) == "1.0 MB"

    def test_gb(self):
        assert format_size(1073741824) == "1.0 GB"
