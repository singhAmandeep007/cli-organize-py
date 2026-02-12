import pytest
from organizer import get_file_extension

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
