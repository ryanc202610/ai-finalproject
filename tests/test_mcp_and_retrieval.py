import os
import pytest
from app.agent import _mcp_call
from app.mcp_server import call_tool
from app.retrieval import retrieve


def test_agent_calls_local_mcp_catalogue_tool_without_network():
    result = _mcp_call("search_catalogue", {"query": "居家 啞鈴 重訓", "max_price": 5000})
    assert [r["id"] for r in result["results"]] == ["FG-D01"]


def test_local_vector_retrieval_cites_metadata_filtered_sources():
    results = retrieve("居家啞鈴重訓", kind="product", max_price=5000)
    assert results
    assert results[0]["id"] == "FG-D01"
    assert all(r["metadata"]["price"] <= 5000 for r in results)


def test_mcp_handoff_tool_requires_confirmation_token(monkeypatch):
    monkeypatch.setenv("FITGEAR_HANDOFF_TOKEN", "test-confirm")
    with pytest.raises(PermissionError):
        call_tool("create_handoff_ticket", {"summary": "refund request", "confirmation_token": "wrong"})
    result = call_tool("create_handoff_ticket", {"summary": "refund request", "confirmation_token": "test-confirm"})
    assert result["created"] is True


def test_mcp_policies_are_retrieved_offline_with_source_id():
    result = _mcp_call("search_policies", {"query": "保固"})
    assert any(r["id"] == "policy-warranty-demo" for r in result["results"])
