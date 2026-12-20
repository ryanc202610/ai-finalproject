"""Read-only tools over the local product catalogue and policies."""
import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load(name: str) -> list[dict[str, Any]]:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def search_products(query: str, budget: int | None = None, max_results: int = 4) -> list[dict[str, Any]]:
    """Search product fields by keyword and optional price cap."""
    terms = {w.casefold() for w in query.split() if len(w) > 1}
    scored = []
    for product in _load("products.json"):
        if budget is not None and product["price"] > budget:
            continue
        text = " ".join(str(v) for v in product.values()).casefold()
        score = sum(term in text for term in terms)
        if score or not terms:
            scored.append((score, product))
    return [p for _, p in sorted(scored, key=lambda pair: (-pair[0], pair[1]["price"]))[:max_results]]


def retrieve_policy(query: str) -> list[dict[str, str]]:
    """Return matching policy snippets with source identifiers."""
    terms = [w.casefold() for w in query.split() if len(w) > 1]
    rows = _load("policies.json")
    return [r for r in rows if any(t in (r["title"] + " " + r["text"]).casefold() for t in terms)]
