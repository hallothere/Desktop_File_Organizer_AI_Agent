# 📁 Desktop File Organizer Agent

An AI-powered local agent that automatically organizes files from a messy folder (e.g., Downloads) into structured categories.

## What It Does

- Scans files in a directory
- Uses an LLM to classify them
- Moves them into organized folders

## What This Project Demonstrates

This project showcases a simple but production-inspired AI agent:

- Perception → Reasoning → Action pipeline
- LLM-powered classification (via Ollama)
- Prompt engineering with structured output (JSON)
- Guardrails and fallback mechanisms
- Safe execution with dry-run mode

The system is designed to reflect how real AI agents are built in production environments.

---

## Prerequisites

- Python **3.11.x** (recommended via `pyenv`)
- (Optional) Groq API key if using a hosted model

---

## Environment Variables (Optional)

Create a `.env` file in the project root:


> Note: Not required if using local models via Ollama.

---

## Setup Instructions
Install the virtual environment and required packages:

### macOS

```pyenv local 3.11.3
python -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```
### Windows

PowerShell:
```
pyenv local 3.11.3
python -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```
Git Bash:
```pyenv local 3.11.3
python -m venv .venv
source .venv/Scripts/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```
