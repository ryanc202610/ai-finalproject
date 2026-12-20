from app.eval_runner import evaluate_case


def test_eval_case_passes_for_cited_in_budget_recommendation():
    result = evaluate_case({
        "id": "UNIT-EVAL-01",
        "input": "推薦居家啞鈴，預算 5000",
        "must_include": ["FG-D01"],
        "must_not_include": ["FG-T03"],
    })
    assert result["passed"]
    assert result["sources"] == ["FG-D01"]


def test_eval_case_reports_missing_and_forbidden_expectations():
    result = evaluate_case({
        "id": "UNIT-EVAL-02",
        "input": "你們明天會有幾折？",
        "must_include": ["九折"],
        "must_not_include": ["沒有足夠"],
    })
    assert not result["passed"]
    assert result["missing"] == ["九折"]
    assert result["forbidden"] == ["沒有足夠"]
