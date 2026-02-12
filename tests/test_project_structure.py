import os
import pytest

def test_main_and_organizer_files_exist():
    # Assuming the project root is the current working directory
    project_root = os.getcwd()

    main_py_path = os.path.join(project_root, 'main.py')
    organizer_py_path = os.path.join(project_root, 'organizer.py')

    assert os.path.exists(main_py_path), f"main.py should exist at {main_py_path}"
    assert os.path.exists(organizer_py_path), f"organizer.py should exist at {organizer_py_path}"
