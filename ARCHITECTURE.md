## End-to-End Workflow

### 1. Orchestration (Entry Point)

**File:** `main.py`

- The process starts in `main()`
- Defines the input directory (`test_data/inbox`)
- Calls the scanner to retrieve files
- Iterates over each file and triggers the agent pipeline

---

### 2. Perception (File Scanning)

**File:** `scanner.py`

- Reads files from the filesystem
- Extracts metadata:
  - filename
  - file extension
  - file size

**Output:**
- A list of `FileItem` objects

---

### 3. Reasoning (Decision Making)

**File:** `organizer.py`

#### Step 3.1 — Plan Creation

- `plan_file_moves(file)` is called
- Responsible for producing a structured "plan":
  - category
  - target folder

---

#### Step 3.2 — Category Selection Strategy

- `choose_category(file)` defines the decision policy:

1. Try LLM-based classification  
2. If it fails → fallback to rule-based classification  

---

#### Step 3.3 — LLM-Based Classification

- `llm_category(file)` is executed
- Calls the LLM interface

---

### 4. LLM Communication (Adapter Layer)

**File:** `llm_client.py`

#### Step 4.1 — Prompt Construction

- Builds a structured prompt including:
  - role definition
  - task instructions
  - strict category constraints
  - JSON output schema

#### Step 4.2 — Model Invocation

- Sends request to local model via `ollama.chat()`

#### Step 4.3 — Output Validation (Guardrails)

- Parses JSON response
- Ensures category is valid
- Applies fallback if:
  - JSON is invalid
  - category is not allowed

---

### 5. Action Planning Output

Back in `organizer.py`:

- A plan dictionary is returned:
```json
{
  "filename": "...",
  "category": "...",
  "target_folder": "..."
}
```
---

### 6. Action Execution

File: `executor.py`

#### Step 6.1 — Execute Plan

execute_plan(...) is called

#### Step 6.2 — Safety Checks

Verifies file exists

Ensures target directory

#### Step 6.3 — File Movement

Uses Path.rename() to move file

Prevents overwriting via automatic renaming

### 7. Safety Mode (Dry Run)

If `dry_run=True`:

No file system changes occur

Actions are printed only

## Full Pipeline Summary

```
main.py (orchestrator)
    ↓
scanner.py (perception)
    ↓
organizer.py (decision layer)
    ↓
llm_client.py (LLM interface)
    ↓
organizer.py (plan creation)
    ↓
executor.py (action layer)
```


---

# Next Step

Now we upgrade the agent to:

> **Use file content (not just filename)**

This is where it starts to feel like a *real AI system*.

---

Say: **“next step content reading”**  
and we’ll add:
- reading `.txt` / `.md`
- sending content to the LLM (with limits)
- improved classification accuracy