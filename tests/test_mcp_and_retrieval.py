import os
import pytest
from app.agent import _mcp_call
from app.mcp_server import call_tool
from app.retrieval import retrieve, chunk_markdown, documents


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
    assert any(r["id"] == "policy-warranty-demo" or r["id"].startswith("doc:customer_service_faq:") for r in result["results"])


def test_markdown_chunks_keep_document_and_heading_metadata():
    chunks = chunk_markdown("# Guide\nIntro\n## Small room\nUse compact gear.\n## Noise\nUse a mat.", "buying_guide")
    assert len(chunks) == 3
    assert chunks[1]["doc_id"] == "buying_guide"
    assert chunks[1]["section"] == "Small room"
    assert chunks[1]["source_id"].startswith("doc:buying_guide:")


def test_qdrant_index_preserves_legacy_source_ids_and_markdown_docs():
    indexed = documents()
    ids = {doc["id"] for doc in indexed}
    assert {"FG-D01", "FG-M04", "FG-T03", "FG-B02", "policy-warranty-demo", "policy-return-shipping-demo"} <= ids
    assert any(doc.get("doc_id") == "buying_guide" for doc in indexed)
    assert any(doc.get("doc_id") == "customer_service_faq" for doc in indexed)


def test_qdrant_path_can_be_isolated_per_test(tmp_path):
    results = retrieve("保固", kind="policy", path=str(tmp_path / "isolated-qdrant"))
    assert any(row["id"] == "policy-warranty-demo" for row in results)


def test_qdrant_retrieves_markdown_section_with_citation():
    results = retrieve("大型器材 樓層 搬運", kind="knowledge", limit=10)
    assert results
    hit = next(row for row in results if row["doc_id"] == "customer_service_faq")
    assert hit["section"] == "運送與樓層搬運"
    assert hit["source_id"].startswith("doc:customer_service_faq:")
