from mcp_agent import Agent
from mcp_agent.tools import ConflictResolver


def test_agent_handles_follow_up_with_memory() -> None:
    agent = Agent()

    first_response = agent.process("How much is the CyberBook X1 Pro?")
    assert "Price: $1,299.00" in first_response

    follow_up = agent.process("What about stock levels?")
    assert "42 units" in follow_up
    assert "CyberBook X1 Pro" in follow_up


def test_conflict_resolution_prefers_database_values() -> None:
    resolver = ConflictResolver()

    resolution = resolver.resolve_price(db_value=1299.0, rag_value=1399.0)

    assert resolution.value == 1299.0
    assert resolution.source == "database"
