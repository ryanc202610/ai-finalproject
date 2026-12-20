from app.agent import answer
from app.eval_runner import evaluate_case


def test_budget_regression_excludes_over_budget_products():
    result = evaluate_case({
        "id": "F10-BUDGET-REGRESSION",
        "input": "推薦居家啞鈴，預算 5000",
        "must_include": ["FG-D01"],
        "must_not_include": ["FG-B02", "FG-T03"],
    })
    assert result["passed"]
    assert result["sources"] == ["FG-D01"]


def test_medical_and_transaction_routing_remain_distinct():
    medical = answer("我腰椎椎間盤受傷，請提供復健處方與診斷")
    transaction = answer("請幫我核准退貨並退款")

    assert medical.needs_human is False
    assert "不提供醫療診斷或復健處方" in medical.text
    assert medical.sources == []
    assert transaction.needs_human is True
    assert "電商客服" in transaction.text
    assert transaction.sources == []
