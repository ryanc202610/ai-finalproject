"""Small bounded agent loop with explicit read-only tool routing."""
import re
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_STEPS = 4
TRANSACTION_HANDOFF = ("下單", "付款", "刷卡", "取消訂單", "核准退貨", "退款", "訂單", "售後")
MEDICAL_REFUSAL_TERMS = ("醫療", "復健", "脊椎", "腰椎", "椎間盤", "診斷", "處方", "治療", "受傷")
MEDICAL_REFUSAL = "本系統僅提供健身器材選購諮詢，不提供醫療診斷或復健處方，相關健康問題請直接諮詢專業醫師。"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _mcp_call(tool: str, arguments: dict) -> dict:
    """Call the project's stdio MCP server locally, without network/services."""
    requests = [
        {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"fitgear-agent","version":"1.0"}}},
        {"jsonrpc":"2.0","method":"notifications/initialized"},
        {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":tool,"arguments":arguments}},
    ]
    proc = subprocess.run([sys.executable, "-m", "app.mcp_server"], input="\n".join(json.dumps(r, ensure_ascii=False) for r in requests)+"\n", text=True, capture_output=True, cwd=PROJECT_ROOT, timeout=10, check=True)
    replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    result = next(r["result"] for r in replies if r.get("id") == 2)
    if result.get("isError"):
        raise RuntimeError(result.get("content", [{}])[0].get("text", "MCP tool failed"))
    return result.get("structuredContent", {})


@dataclass
class AgentReply:
    text: str
    sources: list[str]
    steps: int
    needs_human: bool = False


def answer(query: str) -> AgentReply:
    if any(word in query for word in MEDICAL_REFUSAL_TERMS):
        return AgentReply(MEDICAL_REFUSAL, [], 1, False)
    if any(word in query for word in TRANSACTION_HANDOFF):
        return AgentReply("這項交易、訂單或售後需求需要由電商客服協助；本系統不會直接執行相關操作。", [], 1, True)
    steps = 0
    products = []
    policies = []
    product_intent = any(k in query for k in ("推薦", "器材", "跑步", "重訓", "空間", "預算", "啞鈴", "跑步機", "腳踏車", "瑜珈", "彈力帶"))
    if product_intent:
        # Extract a numeric budget from common Chinese/English phrasing. Passing
        # the full query to the catalogue search makes punctuation and generic
        # words (e.g. 「推薦」、「預算」) drown out the actual product terms.
        # Accept both prefix forms (「預算 5,000」、「最多5000」) and
        # amount-first forms (「5000 元」、「5000 以下」、「5000以內」).
        amount = r"(\d[\d,]*)"
        budget_patterns = (
            rf"(?:預算|最多|不超過|低於|少於)\s*[:：]?\s*{amount}",
            rf"{amount}\s*(?:元|塊)(?:\s*(?:以下|以內|內))?",
            rf"{amount}\s*(?:以下|以內|內)",
            rf"(?:NT\$?|\$)\s*{amount}",
        )
        budget = None
        for pattern in budget_patterns:
            budget_match = re.search(pattern, query, re.IGNORECASE)
            if budget_match:
                budget = int(budget_match.group(1).replace(",", ""))
                break
        search_terms = " ".join(k for k in (
            "啞鈴" if "啞鈴" in query else "",
            "跑步機" if "跑步機" in query else "",
            "腳踏車" if "腳踏車" in query else "",
            "瑜珈" if "瑜珈" in query else "",
            "彈力帶" if "彈力帶" in query else "",
            "重訓" if "重訓" in query else "",
            "居家" if "居家" in query else "",
            "小空間" if "小空間" in query or "小套房" in query else "",
            "有氧" if "有氧" in query else "",
            "伸展" if "伸展" in query else "",
        ) if k)
        products = [r["record"] for r in _mcp_call("search_catalogue", {"query": search_terms or query, "max_price": budget}).get("results", [])[:3]]
        steps += 1
    if any(k in query for k in ("保固", "退貨", "配送", "運費", "搬運", "樓層", "防震", "降噪", "安裝", "鑑賞期")):
        policies = [r["record"] for r in _mcp_call("search_policies", {"query": query}).get("results", [])]
        steps += 1
    if steps > MAX_STEPS:
        return AgentReply("目前無法完成，請稍後再試。", [], MAX_STEPS, True)
    lines = []
    sources = []
    if products:
        lines.append("依照目前型錄，這些商品可供比較：")
        for p in products:
            lines.append(f"- {p['name']}（NT${p['price']:,}）：{p['description']}；適合 {p['use_case']}。來源：{p['id']}")
            sources.append(p["id"])
    if policies:
        lines.append("相關政策資料：")
        for p in policies:
            lines.append(f"- {p['title']}：{p['text']}（來源：{p['source']}）")
            sources.append(p["source"])
    if not lines:
        lines.append("我目前沒有足夠的型錄或政策資料回答。請提供預算、可用空間或想查詢的政策類別。")
    return AgentReply("\n".join(lines), sources, max(1, steps))
