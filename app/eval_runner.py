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
    return {"id": case["id"], "passed": not missing and not forbidden,
            "missing": missing, "forbidden": forbidden,
            "needs_human": reply.needs_human, "sources": reply.sources}


def run(cases: list[dict] | None = None) -> list[dict]:
    if cases is None:
        cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    return [evaluate_case(case) for case in cases if not case.get("id", "").startswith("EXAMPLE")]


def main() -> int:
    results = run()
    for result in results:
        print(f"{'PASS' if result['passed'] else 'FAIL'} {result['id']}: "
              f"missing={result['missing']} forbidden={result['forbidden']}")
    passed = sum(result["passed"] for result in results)
    print(f"Eval: {passed}/{len(results)} passed")
    return 0 if results and passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
