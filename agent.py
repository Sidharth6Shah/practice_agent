"""A minimal agent: an LLM in a loop with tools it can ask us to run."""

import anthropic
from dotenv import load_dotenv

from tools import TOOL_FUNCTIONS, TOOL_SCHEMAS

# Read ANTHROPIC_API_KEY from .env. A value already set in the shell wins.
load_dotenv()

MODEL = "claude-sonnet-5-5"
MAX_TURNS = 10
SYSTEM_PROMPT = (
    "You answer questions about a sales dataset using the tools provided. "
    "You do not know the table's columns, so inspect the schema before querying. "
    "Base every claim on query results, never on assumption."
)


def _run_tool(name: str, arguments: dict) -> tuple[str, bool]:
    """Run one tool. Returns its output and whether it failed."""
    try:
        return TOOL_FUNCTIONS[name](**arguments), False
    except Exception as error:
        return f"Error: {error}", True


def _final_text(response) -> str:
    return "".join(block.text for block in response.content if block.type == "text")


def run(question: str, verbose: bool = True) -> str:
    """Answer a question, looping until the model stops asking for tools."""
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": question}]

    for turn in range(MAX_TURNS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            return _final_text(response)

        messages.append({"role": "assistant", "content": response.content})

        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            output, failed = _run_tool(block.name, block.input)
            if verbose:
                print(f"[turn {turn}] {block.name}({block.input})")
                print(f"  -> {output[:300]}\n")
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": output,
                    "is_error": failed,
                }
            )

        messages.append({"role": "user", "content": results})

    return "Stopped: hit the turn limit without a final answer."
