from __future__ import annotations

"""
Organizer (Decision Layer)

Purpose:
- Decide the best category for each file.
- Build a "plan" describing where the file SHOULD go.

Important:
- This module does NOT move/delete files. It only decides + plans.
- It uses an LLM (via llm_client) for categorization, with a safe fallback.

"""
# llm_category = how to ask the model
# choose_category = strategy + reliability
# plan_file_moves = produce the plan object


from typing import Dict

from src.scanner import FileItem
from src.llm_client import categorize_filename_with_ollama


# Fixed category set (important for control, safety, and consistent folder structure)
CATEGORIES = [
    "Documents",
    "Images",
    "Receipts",
    "Notes",
    "Other",
]


def simple_rule_based_category(file: FileItem) -> str:
    """
    Fallback categorization logic based on file name and extension.

    Why keep this even after adding the LLM?
    - If the LLM returns invalid output (or Ollama is not running), we still want
      the pipeline to work in a predictable way.
    """

    name = file.name.lower()

    # Rule-based classification (very simple and imperfect by design)
    if file.suffix in [".png", ".jpg", ".jpeg"]:
        return "Images"

    # Keywords first (so invoice.pdf becomes Receipts, not Documents)
    if "invoice" in name or "receipt" in name:
        return "Receipts"

    if file.suffix in [".docx", ".pdf"]:
        return "Documents"

    if file.suffix in [".md", ".txt"]:
        return "Notes"

    return "Other"


def llm_category(file: FileItem, model: str = "llama3.2:3b") -> str:
    """
    Primary categorization using the local LLM (Ollama).
    What happens here:
    - We send the filename to the model
    - We restrict the answer to our fixed CATEGORIES list
    - We get back a validated category (guardrails are inside llm_client)
    """

    category, raw = categorize_filename_with_ollama(
        filename=file.name,
        content=file.content,
        allowed_categories=CATEGORIES,
        model=model,
    )

    # Optional: you can uncomment this line for debugging model output
    # print(f"DEBUG LLM raw output for {file.name}: {raw}")

    return category


def choose_category(file: FileItem) -> str:
    """
    Choose a category for a file.

    Strategy:
    1) Try LLM categorization (best semantic understanding)
    2) If anything fails, fall back to rule-based categorization

    This is a simple reliability pattern used in real AI systems.
    """

    try:
        return llm_category(file)
    except Exception:
        # If Ollama is not running, the model name is wrong, or something else fails,
        # we fall back to deterministic rules.
        return simple_rule_based_category(file)


def plan_file_moves(file: FileItem) -> Dict[str, str]:
    """
    Create a plan (NOT execution!) describing where the file should go.

    Returns a small dictionary that the orchestrator can print/log/use later.
    """

    category = choose_category(file)

    return {
        "source_path": str(file.path),
        "filename": file.name,
        "category": category,
        "target_folder": f"test_data/organized/{category}",
    }