"""Deterministic offline sparse-vector retrieval with Chinese character bigrams."""
import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def terms(text: str) -> Counter:
    text = re.sub(r"\s+", "", text.casefold())
    out = Counter()
    # Chinese character bigrams provide a lightweight tokenizer; retain ASCII
    # words and numbers as whole tokens for model names and prices.
    out.update(re.findall(r"[a-z]+|\d+", text))
    chars = re.findall(r"[\u3400-\u9fff]", text)
    out.update(a + b for a, b in zip(chars, chars[1:]))
    return out


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    dot = sum(v * b.get(k, 0) for k, v in a.items())
    denom = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
    return dot / denom if denom else 0.0


def documents() -> list[dict]:
    products = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
    policies = json.loads((DATA / "policies.json").read_text(encoding="utf-8"))
    docs = []
    for item in products:
        docs.append({"id": item["id"], "kind": "product", "text": " ".join(map(str, item.values())), "metadata": {"price": item["price"]}, "record": item})
    for item in policies:
        docs.append({"id": item["source"], "kind": "policy", "text": item["title"] + " " + item["text"], "metadata": {"title": item["title"]}, "record": item})
    return docs


def retrieve(query: str, *, kind: str | None = None, max_price: int | None = None, limit: int = 5) -> list[dict]:
    q = terms(query)
    found = []
    for doc in documents():
        if kind and doc["kind"] != kind:
            continue
        if max_price is not None and doc["kind"] == "product" and doc["metadata"]["price"] > max_price:
            continue
        score = _cosine(q, terms(doc["text"]))
        if score > 0:
            found.append({**doc, "score": score})
    return sorted(found, key=lambda d: (-d["score"], d["id"]))[:limit]
