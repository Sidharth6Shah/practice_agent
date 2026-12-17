"""Command line entry point: python main.py "your question here"."""

import sys

from agent import run

DEFAULT_QUESTION = "Which region had the highest total revenue, and by how much?"

if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION
    print(f"Question: {question}\n")
    print(run(question))
