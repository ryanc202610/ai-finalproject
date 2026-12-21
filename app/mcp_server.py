"""Minimal MCP-compatible stdio server (JSON-RPC 2.0, newline framed)."""
import json
import os
import sys
from app.retrieval import retrieve

PROTOCOL = "2024-11-05"
TOOLS = [
    {"name":"search_catalogue","description":"唯讀搜尋商品型錄，可指定最高價格。","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"max_price":{"type":"integer"}},"required":["query"]}},
    {"name":"search_policies","description":"唯讀搜尋售後、配送與保固政策。","inputSchema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}},
    {"name":"create_handoff_ticket","description":"建立客服接手工單；必須由已授權呼叫者提供 FITGEAR_HANDOFF_TOKEN。","inputSchema":{"type":"object","properties":{"summary":{"type":"string"},"confirmation_token":{"type":"string"}},"required":["summary","confirmation_token"]}},
]


def call_tool(name: str, args: dict) -> dict:
    if name == "search_catalogue":
        return {"results": retrieve(args["query"], kind="product", max_price=args.get("max_price"), limit=5)}
    if name == "search_policies":
        # Merge structured policy records with Markdown FAQ/guide chunks.
        policies = retrieve(args["query"], kind="policy", limit=5)
        knowledge = retrieve(args["query"], kind="knowledge", limit=5)
        combined = sorted(policies + knowledge, key=lambda row: -row["score"])[:5]
        return {"results": combined}
    if name == "create_handoff_ticket":
        expected = os.environ.get("FITGEAR_HANDOFF_TOKEN", "")
        supplied = args.get("confirmation_token", "")
        if not expected or supplied != expected:
            raise PermissionError("需要有效的人工確認 token，未建立工單。")
        # Demo boundary: return a ticket acknowledgement only; no external system is contacted.
        return {"created": True, "ticket_id": "DEMO-HANDOFF-001", "summary": args["summary"]}
    raise ValueError(f"Unknown tool: {name}")


def dispatch(msg: dict):
    method, ident = msg.get("method"), msg.get("id")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {"jsonrpc":"2.0","id":ident,"result":{"protocolVersion":PROTOCOL,"capabilities":{"tools":{}},"serverInfo":{"name":"fitgear-local","version":"1.0.0"}}}
    if method == "ping":
        return {"jsonrpc":"2.0","id":ident,"result":{}}
    if method == "tools/list":
        return {"jsonrpc":"2.0","id":ident,"result":{"tools":TOOLS}}
    if method == "tools/call":
        try:
            result = call_tool(msg["params"]["name"], msg["params"].get("arguments", {}))
            content = [{"type":"text","text":json.dumps(result, ensure_ascii=False)}]
            return {"jsonrpc":"2.0","id":ident,"result":{"content":content,"structuredContent":result,"isError":False}}
        except Exception as exc:
            return {"jsonrpc":"2.0","id":ident,"result":{"content":[{"type":"text","text":str(exc)}],"isError":True}}
    if ident is not None:
        return {"jsonrpc":"2.0","id":ident,"error":{"code":-32601,"message":"Method not found"}}
    return None


def main():
    for line in sys.stdin:
        try:
            response = dispatch(json.loads(line))
            if response is not None:
                sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stderr.write(f"MCP request error: {exc}\n")


if __name__ == "__main__":
    main()
