# Toy agent

An LLM in a loop with two tools, pointed at a CSV. No framework.

## Run it

```bash
uv venv
source .venv/bin/activate
uv pip install anthropic duckdb pandas python-dotenv
# put your key in .env: ANTHROPIC_API_KEY=sk-...
python main.py "Which rep sold the most units in March?"
```

## Files

- `tools.py` — the two functions the model can ask for, plus the schemas that describe them
- `agent.py` — the loop
- `main.py` — entry point
- `data/sales.csv` — the dataset

## What to watch

Run it and read the printed turns. The model is not told to check the schema
first; it works that out from the system prompt and the tool descriptions.
Ask a question needing one query and a question needing several, and compare
the turn counts.

## Things to try

1. Delete the schema hint from `SYSTEM_PROMPT` and see what breaks.
2. Ask for a column that does not exist and watch the error go back into the loop.
3. Set `MAX_TURNS = 1` and see the limit hit.
4. Add a third tool, for example one that returns the row count.
