"""Tools the agent can ask us to run.

Each tool is an ordinary Python function. TOOL_SCHEMAS describes them to the
model; TOOL_FUNCTIONS maps a tool name back to the function that runs it.
"""

import duckdb

DATA_PATH = "data/sales.csv"


def _connect() -> duckdb.DuckDBPyConnection:
    """Open an in-memory database with the CSV exposed as a `sales` table."""
    connection = duckdb.connect()
    connection.sql(f"CREATE VIEW sales AS SELECT * FROM '{DATA_PATH}'")
    return connection


def get_schema() -> str:
    """Return the column names and types of the sales table."""
    rows = _connect().sql("DESCRIBE sales").fetchall()
    return "\n".join(f"{name}: {dtype}" for name, dtype, *_ in rows)


def run_query(sql: str) -> str:
    """Run a read-only SELECT query against the sales table."""
    if not sql.lstrip().upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed.")
    return _connect().sql(sql).df().to_string(index=False)


TOOL_SCHEMAS = [
    {
        "name": "get_schema",
        "description": "Get the column names and types of the sales table.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "run_query",
        "description": "Run a read-only SELECT query against the sales table.",
        "input_schema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "A SELECT statement reading from the sales table.",
                }
            },
            "required": ["sql"],
        },
    },
]

TOOL_FUNCTIONS = {
    "get_schema": get_schema,
    "run_query": run_query,
}
