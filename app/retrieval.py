"""Offline Chinese-bigram vector retrieval persisted in embedded Qdrant."""
import json
import os
import re
import zlib
import uuid
from collections import Counter
from pathlib import Path
from qdrant_client import QdrantClient, models

DATA = Path(__file__).resolve().parent.parent / "data"
COLLECTION = "fitgear_kb"
VECTOR_SIZE = 512


def terms(text: str) -> Counter:
    text = re.sub(r"\s+", "", text.casefold())
    tokens = re.findall(r"[a-z]+|\d+|[\u3400-\u9fff]", text)
    out = Counter()
    for token in tokens:
        out[token] += 1
    for left, right in zip(tokens, tokens[1:]):
        if re.fullmatch(r"[\u3400-\u9fff]", left) and re.fullmatch(r"[\u3400-\u9fff]", right):
            out[left + right] += 1
    return out


def embed(text: str) -> list[float]:
    """Hash bigram/word features to a fixed vector; fully offline, no API/model."""
    vector = [0.0] * VECTOR_SIZE
    for token, count in terms(text).items():
        hashed = zlib.crc32(token.encode("utf-8"))
        vector[hashed % VECTOR_SIZE] += (1.0 if hashed & 0x80000000 else -1.0) * (1 + count) ** 0.5
    norm = sum(v * v for v in vector) ** 0.5
    return [v / norm for v in vector] if norm else vector


def chunk_markdown(text: str, doc_id: str) -> list[dict]:
    """Split on ## headings and preserve a stable section source identifier."""
    sections = re.split(r"(?m)(?=^##\s+)", text.strip())
    chunks = []
    for index, section in enumerate(sections):
        section = section.strip()
        if not section:
            continue
        lines = section.splitlines()
        heading = lines[0].removeprefix("## ").strip() if lines[0].startswith("## ") else "文件摘要"
        slug = re.sub(r"[^\w\-]+", "-", heading, flags=re.UNICODE).strip("-").lower() or f"section-{index}"
        source_id = f"doc:{doc_id}:{slug}"
        chunks.append({"id": source_id, "kind": "knowledge", "text": section,
                       "doc_id": doc_id, "section": heading, "source_id": source_id,
                       "metadata": {"doc_id": doc_id, "section": heading},
                       "record": {"title": heading, "text": section, "source": source_id, "doc_id": doc_id}})
    return chunks


def documents() -> list[dict]:
    products = json.loads((DATA / "products.json").read_text(encoding="utf-8"))
    policies = json.loads((DATA / "policies.json").read_text(encoding="utf-8"))
    docs = []
    for item in products:
        docs.append({"id": item["id"], "source_id": item["id"], "kind": "product",
                     "text": " ".join(map(str, item.values())), "metadata": {"price": item["price"]}, "record": item})
    for item in policies:
        docs.append({"id": item["source"], "source_id": item["source"], "kind": "policy",
                     "text": item["title"] + " " + item["text"], "metadata": {"title": item["title"]}, "record": item})
    docs_dir = DATA / "docs"
    if docs_dir.exists():
        for path in sorted(docs_dir.glob("*.md")):
            docs.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.stem))
    return docs


def _point_id(doc: dict) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "fitgear:" + doc["id"]))


def _filter(kind: str | None, max_price: int | None, query_features: list[str]):
    must = []
    if kind:
        must.append(models.FieldCondition(key="kind", match=models.MatchValue(value=kind)))
    if max_price is not None:
        must.append(models.FieldCondition(key="metadata.price", range=models.Range(lte=max_price)))
    if query_features:
        # Dense feature hashing can collide. Require at least one exact shared
        # token before cosine ranking so unrelated products never leak in.
        must.append(models.FieldCondition(key="features", match=models.MatchAny(any=query_features)))
    return models.Filter(must=must) if must else None


def open_client(path: str | None = None, url: str | None = None):
    """Select remote Qdrant only when explicitly configured, else embedded local."""
    remote_url = url or os.getenv("QDRANT_URL")
    if remote_url:
        return QdrantClient(url=remote_url)
    db_path = path or os.getenv("QDRANT_PATH", "./qd")
    os.makedirs(db_path, exist_ok=True)
    return QdrantClient(path=db_path)


def retrieve(query: str, *, kind: str | None = None, max_price: int | None = None,
             limit: int = 5, path: str | None = None) -> list[dict]:
    """Index current JSON/Markdown sources and query embedded Qdrant locally.

    Each call opens and closes its own local client. This keeps tests isolated
    via QDRANT_PATH and avoids retaining an embedded database file lock between
    MCP subprocess calls.
    """
    docs = documents()
    client = open_client(path=path)
    try:
        if not client.collection_exists(COLLECTION):
            client.create_collection(COLLECTION, vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE))
        valid_ids = {_point_id(doc) for doc in docs}
        existing, _ = client.scroll(COLLECTION, limit=10000, with_payload=False, with_vectors=False)
        stale = [point.id for point in existing if str(point.id) not in valid_ids]
        if stale:
            client.delete(COLLECTION, points_selector=models.PointIdsList(points=stale), wait=True)
        points = [models.PointStruct(id=_point_id(doc), vector=embed(doc["text"]),
                                     payload={**doc, "features": list(terms(doc["text"]).keys())}) for doc in docs]
        if points:
            client.upsert(COLLECTION, points=points, wait=True)
        query_features = list(terms(query).keys())
        candidate_limit = min(max(limit * 20, 50), 500)
        hits = client.query_points(COLLECTION, query=embed(query),
                                   query_filter=_filter(kind, max_price, query_features), limit=candidate_limit).points
        min_overlap = 2 if len(query_features) >= 3 else 1
        ranked = [hit for hit in hits if len(set(query_features) & set(hit.payload.get("features", []))) >= min_overlap]
        return [{**hit.payload, "score": round(hit.score, 6)} for hit in ranked[:limit]]
    finally:
        client.close()
