"""Interactive demonstration of the multi-tool coordination agent."""

from __future__ import annotations

from mcp_agent import Agent


def run_demo() -> None:
    agent = Agent()
    queries = [
        "介绍一下 CyberBook X1 Pro，它多少钱？",
        "What about the stock situation?",
        "Great, is there anything I should keep in mind for safety?",
    ]

    for query in queries:
        print("=" * 80)
        print(f"USER: {query}")
        response = agent.process(query, emit_logs=True)
        print("-" * 80)
        print(f"AGENT: {response}\n")


if __name__ == "__main__":
    run_demo()
