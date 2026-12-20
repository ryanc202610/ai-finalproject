from app.agent import answer, MAX_STEPS
from app.tools import search_products, retrieve_policy

def test_product_search_cites_catalogue():
    results = search_products("啞鈴 居家重訓", budget=5000)
    assert results and results[0]["id"] == "FG-D01"
    reply = answer("推薦居家啞鈴，預算 5000")
    assert "FG-D01" in reply.sources
    assert reply.steps <= MAX_STEPS

def test_policy_retrieval_has_source():
    rows = retrieve_policy("商品保固")
    assert rows and rows[0]["source"] == "policy-warranty-demo"

def test_sensitive_requests_are_handed_off():
    reply = answer("我受傷了，請建議治療器材")
    assert reply.needs_human
    assert not reply.sources

def test_unknown_question_does_not_invent():
    reply = answer("你們明天會打折嗎")
    assert "沒有足夠" in reply.text
