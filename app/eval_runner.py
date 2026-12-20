"""Small deterministic evaluator for the local FitGear agent cases."""
import json
from pathlib import Path
from app.agent import answer

CASES_PATH = Path(__file__).resolve().parent.parent / "evals" / "cases.json"


def evaluate_case(case: dict) -> dict:
    reply = answer(case["input"])
    # Include structured fields as well as prose so eval expectations can
    # assert on citations and routing state (for example needs_human=False).
    output = " ".join((
        reply.text,
        " ".join(reply.sources),
        f"needs_human={reply.needs_human}",
    ))
    missing = [term for term in case.get("must_include", []) if term not in output]
    forbidden = [term for term in case.get("must_not_include", []) if term in output]
    expected_sources = [x for x in case.get("must_include", []) if x.startswith(("FG-", "policy-"))]
    return {"id": case["id"], "passed": not missing and not forbidden,
            "missing": missing, "forbidden": forbidden, "expected_sources": expected_sources,
            "needs_human": reply.needs_human, "sources": reply.sources}


def run(cases: list[dict] | None = None) -> list[dict]:
    if cases is None:
        cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    return [evaluate_case(case) for case in cases if not case.get("id", "").startswith("EXAMPLE")]


def summarize(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(bool(row["passed"]) for row in results)
    # For cases with a required source ID, reciprocal rank is a compact
    # retrieval metric. Source ordering is the retriever's relevance ranking.
    rr = []
    for row in results:
        expected = [x for x in row.get("expected_sources", [])]
        if expected:
            rank = next((i for i, source in enumerate(row.get("sources", []), 1) if source in expected), None)
            rr.append(1 / rank if rank else 0.0)
    return {"passed": passed, "total": total, "accuracy": passed / total if total else 0.0,
            "mrr": sum(rr) / len(rr) if rr else None, "retrieval_cases": len(rr)}


def main() -> int:
    results = run()
    for result in results:
        print(f"{'PASS' if result['passed'] else 'FAIL'} {result['id']}: "
              f"missing={result['missing']} forbidden={result['forbidden']}")
    summary = summarize(results)
    mrr_text = "n/a" if summary["mrr"] is None else f"{summary['mrr']:.3f}"
    print(f"Eval: {summary['passed']}/{summary['total']} passed; accuracy={summary['accuracy']:.1%}; MRR={mrr_text}")
    return 0 if results and summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
