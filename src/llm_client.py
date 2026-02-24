from __future__ import annotations

"""
LLM Client (Ollama)

Purpose:
- Provide a single function that asks a local Ollama model to categorize a file.
- Keep all "how do we talk to the LLM?" logic in one place, so the rest of the
  project stays clean and testable.

Safety notes:
- This module only *decides* (returns text). It does NOT move/delete files.
"""

import json
from typing import List, Tuple

import ollama


def categorize_filename_with_ollama(
    *,
    filename: str,
    content: str | None,
    allowed_categories: List[str],
    model: str = "llama3.2:3b",
) -> Tuple[str, str]:
    """
    Ask Ollama to categorize a filename into one of the allowed categories.

    Returns:
        (category, raw_model_text)

    - category is always guaranteed to be one of allowed_categories.
    - raw_model_text is returned for debugging/logging.

    Why return raw text too?
    - LLMs sometimes produce unexpected output.
    - Keeping the raw response helps you debug prompt/output issues quickly.
    """

    # We force the model to answer in JSON so it's easier to parse and validate.
    # NOTE: Even with this, LLMs can still occasionally output non-JSON.

    # Build optional content section (only if available)
    content_section = ""
    if content:
        content_section = f"\nFile content (truncated):\n{content[:500]}\n"
    
    prompt = f"""
    You are a careful file organizer.

    Classify the file into EXACTLY ONE of these categories:
    {allowed_categories}

    You are given:
    - Filename
    - Optional file content

    Use BOTH signals if available.

    Rules:
    - Return ONLY valid JSON (no markdown, no explanations)
    - Use this schema exactly: {{"category": "<one_of_the_allowed_categories>"}}
    - If unsure, choose "Other" (only if "Other" is in the allowed list)

    Filename: {filename}
    {content_section}
    """.strip()

    # Call the local Ollama model
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )

    # The Ollama python client returns the assistant text here:
    raw_text = response["message"]["content"].strip()

    # Try to parse JSON safely.
    # If anything goes wrong, we fall back to a safe default.
    category = _safe_parse_category(
        raw_text=raw_text,
        allowed_categories=allowed_categories,
    )

    return category, raw_text


def _safe_parse_category(*, raw_text: str, allowed_categories: List[str]) -> str:
    """
    Convert the model response into a valid category.

    Guardrails:
    - If parsing fails, default to "Other" (if available) else first category.
    - If parsed category is not in allowed list, default similarly.
    """

    # Choose a safe fallback
    fallback = "Other" if "Other" in allowed_categories else allowed_categories[0]

    try:
        data = json.loads(raw_text)
        candidate = str(data.get("category", "")).strip()
    except Exception:
        return fallback

    if candidate in allowed_categories:
        return candidate

    return fallback
