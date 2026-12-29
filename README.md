# AI Engineering Toolkit CLI

A production-grade Python CLI toolkit demonstrating professional Python
engineering practices: modular architecture, strict typing, Pydantic
configuration, structured logging, comprehensive tests, and clean packaging.

## Why this project exists

It establishes the engineering baseline for every subsequent assignment:

- type-safe code (`mypy --strict`)
- validated configuration (Pydantic)
- structured logging (never `print`-based)
- environment-driven config (12-factor)
- automated tests (unit + integration)
- reproducible setup (editable install, pinned deps)

## Features

- **Pydantic configuration** — every setting validated at startup, clear errors
- **Structured logging** — console + optional file handlers, idempotent
- **System info service** — injectable, no global state
- **CLI subcommands** — `info`, `sysinfo`, `config`
- **Env-driven** — `TOOLKIT_*` variables, `.env` support, no secrets in code
- **Tested** — 20+ tests, offline-safe, no network calls

## Requirements

- Python 3.11+
- pip

## Installation

```bash
git clone https://github.com/<your-username>/ai-engineering-lab.git
cd ai-engineering-lab

python -m venv .venv

# Activate
source .venv/bin/activate          # macOS / Linux
.\.venv\Scripts\Activate.ps1       # Windows PowerShell

pip install -e ".[dev]"
cp .env.example .env               # PowerShell: Copy-Item .env.example .env