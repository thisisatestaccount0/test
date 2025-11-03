from mcp_agent.tools import RAGTool


def test_rag_tool_returns_expected_document() -> None:
    rag_tool = RAGTool()

    docs = rag_tool.retrieve("Tell me about the CyberBook X1 Pro laptop.")

    assert docs, "Expected at least one document to be returned."
    top_doc = docs[0]
    assert top_doc["id"] == "cyberbook-x1-overview"
    assert "neural accelerator" in top_doc["summary"].lower()
