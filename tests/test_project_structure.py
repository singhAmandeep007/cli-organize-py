import os
import pytest

def test_package_structure_exists():
    project_root = os.getcwd()
    package_dir = os.path.join(project_root, 'cli_organize_py')
    main_py_path = os.path.join(package_dir, 'main.py')
    organizer_py_path = os.path.join(package_dir, 'organizer.py')
    init_py_path = os.path.join(package_dir, '__init__.py')

    assert os.path.isdir(package_dir), f"Package directory '{package_dir}' should exist"
    assert os.path.exists(main_py_path), f"main.py should exist at {main_py_path}"
    assert os.path.exists(organizer_py_path), f"organizer.py should exist at {organizer_py_path}"
    assert os.path.exists(init_py_path), f"__init__.py should exist at {init_py_path}"
