from mcp_agent.tools import DatabaseTool


def test_database_tool_returns_price_and_stock() -> None:
    db_tool = DatabaseTool()

    product = db_tool.get_product("CyberBook X1 Pro")

    assert product["price"] == 1299.0
    assert product["stock"] == 42
