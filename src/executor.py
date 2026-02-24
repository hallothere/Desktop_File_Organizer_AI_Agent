from __future__ import annotations

"""
Executor (Action Layer)

Purpose:
- Execute a plan created by the Decision Layer (organizer.py).
- Create folders if needed.
- Move files safely.

Safety:
- dry_run=True simulates actions (prints only, no changes).
- Never deletes files.
"""

from pathlib import Path
from typing import Dict


def ensure_dir(path: Path, dry_run: bool) -> None:
    """Ensure the target directory exists (or simulate in dry-run)."""
    if path.exists():
        return

    if dry_run:
        print(f"[DRY RUN] Would create folder: {path}")
        return

    path.mkdir(parents=True, exist_ok=True)
    print(f"[OK] Created folder: {path}")


def move_file_safely(src: Path, dest_dir: Path, dry_run: bool) -> Path:
    """
    Move a file into dest_dir safely.

    Guardrails:
    - No overwriting: if the destination exists, append ' (1)', ' (2)', etc.
    - If dry_run=True, only prints actions.

    Returns:
        Final destination path (even in dry-run mode).
    """
    dest_dir = dest_dir.resolve()
    ensure_dir(dest_dir, dry_run=dry_run)

    dest_path = dest_dir / src.name

    # Avoid overwriting existing files by choosing a new name
    if dest_path.exists():
        stem = src.stem
        suffix = src.suffix
        counter = 1
        while True:
            candidate = dest_dir / f"{stem} ({counter}){suffix}"
            if not candidate.exists():
                dest_path = candidate
                break
            counter += 1

    if dry_run:
        print(f"[DRY RUN] Would move: {src} -> {dest_path}")
        return dest_path

    # Actually move the file
    src.rename(dest_path)
    print(f"[OK] Moved: {src.name} -> {dest_path}")
    return dest_path


def execute_plan(*, plan: Dict[str, str], inbox_dir: Path, dry_run: bool = True) -> Path:
    """
    Execute a single plan dictionary produced by organizer.plan_file_moves.

    plan example:
    {
      "filename": "invoice.pdf",
      "category": "Receipts",
      "target_folder": "test_data/organized/Receipts"
    }
    """
    # ✅ Use the exact scanned path (more robust than inbox_dir/filename)
    src = Path(plan["source_path"]).resolve()
    target_folder: Path = Path(plan["target_folder"]).resolve()

    # If the file is already moved (or missing), fail safely (don’t crash whole run)
    if not src.exists():
        print(f"[WARN] Source file not found (skipping): {src}")
        return target_folder / Path(plan["filename"]).name

    return move_file_safely(src=src, dest_dir=target_folder, dry_run=dry_run)