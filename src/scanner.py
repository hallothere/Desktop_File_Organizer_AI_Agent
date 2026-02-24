from __future__ import annotations
# Allows modern type hints (cleaner typing syntax)

from dataclasses import dataclass
from pathlib import Path
from typing import List


# This dataclass represents a single file and its metadata
@dataclass(frozen=True)
class FileItem:
    path: Path          # Full file path
    name: str           # File name (e.g., "invoice.pdf")
    suffix: str         # File extension (e.g., ".pdf")
    size_bytes: int     # File size in bytes
    content: str | None = None # Optional text content (for LLM)


def scan_directory(inbox_dir: Path) -> List[FileItem]:
    """
    Scan a directory and return metadata for all files (not folders).

    Safety:
    - Read-only (no moves/deletes)
    - Reads file content ONLY for .txt/.md (truncated) to help the LLM
    """

    inbox_dir = inbox_dir.resolve()

    if not inbox_dir.exists():
        raise FileNotFoundError(f"Inbox directory not found: {inbox_dir}")
    if not inbox_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {inbox_dir}")

    items: List[FileItem] = []

    # Iterate through every item in the directory
    for p in sorted(inbox_dir.iterdir()):
        # Skip directories
        if not p.is_file():
            continue

        # Default: no content (only for text-based files)
        content: str | None = None

        # Read content safely for text files only (helps content-aware classification)
        if p.suffix.lower() in [".txt", ".md"]:
            try:
                content = p.read_text(encoding="utf-8")[:1000]
            except Exception:
                content = None  # Fail safely (e.g., encoding issues)

        # Append exactly once per file
        items.append(
            FileItem(
                path=p,
                name=p.name,
                suffix=p.suffix.lower(),
                size_bytes=p.stat().st_size,
                content=content,
            )
        )
    
    print(f"[DEBUG] iterdir count: {len(list(inbox_dir.iterdir()))}, files found: {len(items)}")

    # IMPORTANT: return must be OUTSIDE the loop
    return items