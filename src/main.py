from __future__ import annotations

"""
Main (Orchestrator)

Purpose:
- Run the end-to-end workflow:
  1) Scan inbox (perception)
  2) Decide category + target folder (reasoning / planning)
  3) Execute moves (action layer) with a safety toggle (dry-run)

Notes:
- dry_run=True  -> prints actions only (no file system changes)
- dry_run=False -> actually moves files
"""

from pathlib import Path

from src.executor import execute_plan
from src.organizer import plan_file_moves
from src.scanner import scan_directory


def main() -> None:
    # Directory to scan (safe test folder)
    inbox = Path("test_data/inbox")

    # Safety switch: keep True while developing/testing
    dry_run = False

    # 1) Perception: read-only scan of files
    items = scan_directory(inbox)


    print(f"Scanned: {inbox.resolve()}")
    print(f"Found {len(items)} file(s):\n")

    print("\nPlanned actions:\n")

    # Track which source paths we've already processed (avoids duplicate execution)
    seen_sources = set()

    # 2) Reasoning + 3) Action (dry-run or real execution)
    for i, item in enumerate(items, start=1):
        # Decision layer: create a plan (category + target folder) for this file
        plan = plan_file_moves(item)

        # Deduplicate by exact source path (robust against accidental duplicates)
        src = plan["source_path"]
        if src in seen_sources:
            print(f"{i:02d}. {plan['filename']} → (duplicate, skipping)")
            continue
        seen_sources.add(src)

        # Show whether we had content available (helps explain the "content-aware" upgrade)
        content_flag = "with content" if item.content else "filename only"

        # Print the decision
        print(
            f"{i:02d}. {plan['filename']} → {plan['category']} "
            f"[{content_flag}] "
            f"(target: {plan['target_folder']})"
        )

        # Action layer: executes the plan safely
        execute_plan(plan=plan, inbox_dir=inbox, dry_run=dry_run)


if __name__ == "__main__":
    main()