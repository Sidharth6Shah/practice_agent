# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A deliberately minimal teaching agent: a Claude model in a hand-written tool-use loop, answering questions about `data/sales.csv` via DuckDB. No agent framework. Keep it small and readable; that is the point of the project.

## Setup and running

```bash
uv venv
source .venv/bin/activate
uv pip install anthropic duckdb pandas python-dotenv
# put your key in .env: ANTHROPIC_API_KEY=sk-...
python main.py "Which rep sold the most units in March?"
```

With no arguments, `main.py` asks a default question. Run from the repo root: `tools.py` opens the CSV at the relative path `data/sales.csv`.

There is no dependency manifest, test suite, or linter configured.

## Architecture

- `agent.py` — `run(question)` is the loop. It calls `client.messages.create` with `TOOL_SCHEMAS`. When `stop_reason != "tool_use"` it returns the text. Otherwise it runs each `tool_use` block, sends the results back as `tool_result` blocks (with `is_error` set when a tool raises), and loops. The loop stops at `MAX_TURNS`. `MODEL`, `MAX_TURNS`, and `SYSTEM_PROMPT` are module constants. The system prompt is what makes the model inspect the schema before querying. Tool exceptions are caught in `_run_tool` and returned to the model as `"Error: ..."` strings, not raised.
- `tools.py` — each tool is a plain function, and each call opens a fresh in-memory DuckDB connection with a `sales` view over the CSV. Two structures must stay in sync: `TOOL_SCHEMAS` (the JSON schemas sent to the model) and `TOOL_FUNCTIONS` (name → function, used for dispatch). To add a tool, write the function and add an entry to both. Its schema's property names must match the function's keyword arguments, because they are passed as `**block.input`. `run_query` allows only statements that begin with `SELECT`.

## README experiments

The README suggests these exercises, and changes may be asked for with them in mind: removing the schema hint from `SYSTEM_PROMPT`, querying a nonexistent column to watch the error feed back into the loop, setting `MAX_TURNS = 1`, and adding a third tool (for example, a row count).

## API key

`agent.py` calls `load_dotenv()` on import, so `ANTHROPIC_API_KEY` is read from `.env` in the repo root (git-ignored; `.env.example` is the committed template). A key already exported in the shell takes precedence.
