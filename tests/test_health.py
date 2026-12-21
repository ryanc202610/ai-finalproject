from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint_reports_ok():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_page_contains_demo_cards_and_chat_source_indicators():
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    html = response.text
    for label in ["預算 5000 居家重訓", "公寓樓層搬運與防震", "膝蓋受傷復健器材", "直接辦理退貨退款"]:
        assert label in html
    assert "fetch('/api/chat'" in html
    assert "needs_human===true" in html
    assert "badge" in html
