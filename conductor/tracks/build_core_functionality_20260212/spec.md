# Specification for 'Build the core functionality for organizing files by extension, including dry run mode and conflict resolution.'

## User Stories
- As a general computer user, I want to easily organize my messy download folder by file type so that I can quickly find what I need.
- As a general computer user, I want to be able to preview the organization changes before they are applied so that I can avoid accidental file movements.

## Functional Requirements
- The tool should identify and group files by their extensions (e.g., .jpg, .docx, .mp4).
- The tool should create destination folders for each file type (e.g., "Images", "Documents", "Videos").
- The tool should include a "dry run" mode to display proposed changes without executing them.

## Conflict Resolution
- When a file with the same name already exists in the destination folder, the tool should prompt the user for a decision (overwrite, skip, rename).