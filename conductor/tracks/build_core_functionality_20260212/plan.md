# Implementation Plan: Build the core functionality for organizing files by extension, including dry run mode and conflict resolution.

## Phase 1: Setup and Basic File Identification [checkpoint: fd50e57]

- [x] Task: Set up the basic Python project structure. e478c81
    - [ ] Write a test for project structure setup.
    - [ ] Implement initial project structure (e.g., `main.py`, `organizer.py`).
- [x] Task: Implement file extension identification. 01150cc
    - [ ] Write tests for file extension identification (e.g., `get_file_extension('image.jpg')` returns 'jpg').
    - [ ] Implement a function to extract file extensions from filenames.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Setup and Basic File Identification' (Protocol in workflow.md)

## Phase 2: File Organization and Dry Run [checkpoint: 2b9ba18]

- [x] Task: Implement folder creation based on file types. 4e1d80b
    - [ ] Write tests for folder creation (e.g., `create_directory('Documents')` creates a folder).
    - [ ] Implement a function to create destination directories if they don't exist.
- [x] Task: Implement file movement logic. 6edbace
    - [ ] Write tests for file movement (e.g., `move_file('source/file.txt', 'dest/file.txt')` moves the file).
    - [ ] Implement a function to move files from source to destination.
- [x] Task: Implement dry run mode. 6dce0af
    - [ ] Write tests for dry run mode (e.g., `dry_run_move('source/file.txt', 'dest/file.txt')` logs the action without moving).
    - [ ] Implement logic to simulate file movements and print actions without executing them.
- [x] Task: Conductor - User Manual Verification 'Phase 2: File Organization and Dry Run' (Protocol in workflow.md)

## Phase 3: Conflict Resolution and Integration [checkpoint: 177013a]

- [x] Task: Implement conflict resolution. d054aa4
    - [ ] Write tests for conflict resolution (e.g., `handle_conflict('file.txt', 'dest/', 'overwrite')` performs the chosen action).
    - [ ] Implement a function to prompt the user for action (overwrite, skip, rename) when a file conflict occurs.
- [x] Task: Integrate all components. a09cb91
    - [ ] Write integration tests that simulate a full organization run with dry run and conflict scenarios.
    - [ ] Create a main orchestration logic that combines file identification, folder creation, movement, dry run, and conflict resolution.
- [x] Task: Add basic CLI argument parsing. d5e761f
    - [ ] Write tests for argument parsing (e.g., `--source`, `--destination`, `--dry-run`).
    - [ ] Implement `argparse` to handle command-line arguments.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Conflict Resolution and Integration' (Protocol in workflow.md)
