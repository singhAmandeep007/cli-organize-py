#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/" && pwd)"
DEMO_DIR="$REPO_ROOT/demo"
SEED_DIR="$DEMO_DIR/seed"
ORG_DIR="$DEMO_DIR/organized"
POETRY_ACTIVE=0
USE_POETRY_RUN=0

FILE_EXTENSIONS=(
  txt doc docx pdf odt rtf tex wpd log md
  jpg jpeg png gif bmp tiff webp heic raw svg ico
  mp4 mov avi mkv flv wmv webm mpeg
  mp3 wav aac flac ogg wma m4a
  zip tar gz rar 7z bz2 xz z
  xls xlsx csv ods
  ppt pptx odp
  exe msi dmg app
  py js html css java c cpp h json xml
)

random_name() {
  head -c 64 /dev/urandom | LC_ALL=C tr -dc A-Za-z0-9 | cut -c 1-10
}

random_size() {
  # Random size between 128 and 8192 bytes
  local min=128
  local max=8192
  echo $((min + RANDOM % (max - min + 1)))
}

seed_folder() {
  local ext_count
  read -r -p "Number of distinct extensions (default 20): " ext_count
  ext_count=${ext_count:-20}
  if (( ext_count < 1 )); then
    echo "Extension count must be at least 1."
    return
  fi
  if (( ext_count > ${#FILE_EXTENSIONS[@]} )); then
    echo "Extension count exceeds available types (${#FILE_EXTENSIONS[@]})."
    return
  fi

  mkdir -p "$SEED_DIR"

  local -a pool
  local -a chosen
  local total_files=0
  pool=("${FILE_EXTENSIONS[@]}")

  while (( ${#chosen[@]} < ext_count )); do
    local idx=$((RANDOM % ${#pool[@]}))
    chosen+=("${pool[$idx]}")
    pool=("${pool[@]:0:$idx}" "${pool[@]:$((idx + 1))}")
  done

  for ext in "${chosen[@]}"; do
    local per_ext=$((1 + RANDOM % 10))
    for _ in $(seq 1 "$per_ext"); do
      local name
      name="$(random_name)"
      local size
      size="$(random_size)"
      local path="$SEED_DIR/$name.$ext"
      head -c "$size" /dev/urandom | LC_ALL=C tr -dc A-Za-z0-9 >"$path"
      total_files=$((total_files + 1))
    done
  done

  echo "Seeded $total_files files across $ext_count extensions in: $SEED_DIR"
  echo "Run: python $SCRIPT_DIR/main.py $SEED_DIR --destination $ORG_DIR"
}

activate_poetry_env() {
  if ! command -v poetry >/dev/null 2>&1; then
    echo "Poetry not found in PATH."
    return
  fi

  local env_path
  env_path="$(poetry env info -p 2>/dev/null || true)"
  if [[ -z "$env_path" || ! -d "$env_path" ]]; then
    echo "Poetry environment not found. Run 'poetry install' first."
    return
  fi

  # shellcheck disable=SC1090
  source "$env_path/bin/activate"
  POETRY_ACTIVE=1
  echo "Poetry env activated: $env_path"
}

toggle_poetry_run() {
  if ! command -v poetry >/dev/null 2>&1; then
    echo "Poetry not found in PATH."
    return
  fi

  if (( USE_POETRY_RUN == 0 )); then
    USE_POETRY_RUN=1
    echo "Poetry run enabled."
  else
    USE_POETRY_RUN=0
    echo "Poetry run disabled."
  fi
}

run_cli_command() {
  local mode="$1"
  local cmd=("python" "$SCRIPT_DIR/main.py" "$SEED_DIR" "--destination" "$ORG_DIR")

  if [[ "$mode" == "dry" ]]; then
    cmd+=("--dry-run")
  fi

  if (( USE_POETRY_RUN == 1 )); then
    cmd=("poetry" "run" "${cmd[@]}")
  fi

  if [[ ! -d "$SEED_DIR" ]]; then
    echo "Seed folder missing: $SEED_DIR"
    return
  fi

  echo "Running: ${cmd[*]}"
  "${cmd[@]}"
}

confirm_and_delete() {
  local target="$1"
  if [[ ! -d "$target" ]]; then
    echo "Nothing to delete at: $target"
    return
  fi

  read -r -p "Delete '$target'? (yes/no): " confirm
  if [[ "$confirm" == "yes" ]]; then
    rm -rf "$target"
    echo "Deleted: $target"
  else
    echo "Skipped delete."
  fi
}

show_summary() {
  echo "Seed folder: $SEED_DIR"
  if [[ -d "$SEED_DIR" ]]; then
    find "$SEED_DIR" -type f | wc -l | xargs echo "  Files:"
  else
    echo "  (missing)"
  fi

  echo "Organized folder: $ORG_DIR"
  if [[ -d "$ORG_DIR" ]]; then
    find "$ORG_DIR" -type f | wc -l | xargs echo "  Files:"
  else
    echo "  (missing)"
  fi

  echo "\nTop-level under demo:"
  if [[ -d "$DEMO_DIR" ]]; then
    ls -la "$DEMO_DIR"
  else
    echo "  (missing)"
  fi
}

while true; do
  echo "\nDemo Tools"
  echo "1) Seed folder"
  echo "2) Delete seed folder"
  echo "3) Delete organized folder"
  echo "4) Show tree/summary"
  echo "5) Run organize"
  echo "6) Run dry-run organize"
  echo "7) Activate poetry env"
  echo "8) Toggle poetry run"
  echo "9) Exit"

  read -r -p "Choose an option: " choice
  case "$choice" in
    1) seed_folder ;;
    2) confirm_and_delete "$SEED_DIR" ;;
    3) confirm_and_delete "$ORG_DIR" ;;
    4) show_summary ;;
    5) run_cli_command "run" ;;
    6) run_cli_command "dry" ;;
    7) activate_poetry_env ;;
    8) toggle_poetry_run ;;
    9) exit 0 ;;
    *) echo "Invalid choice." ;;
  esac
done
