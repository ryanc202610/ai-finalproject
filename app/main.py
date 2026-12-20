from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app.agent import answer

app = FastAPI(title="FitGear AI 選購助手")

class Ask(BaseModel):
    query: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/chat")
def chat(body: Ask):
    reply = answer(body.query)
    return {"answer": reply.text, "sources": reply.sources, "steps": reply.steps, "needs_human": reply.needs_human}

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><meta charset='utf-8'><title>FitGear AI</title><h1>FitGear AI 選購助手</h1><p>描述預算、空間、訓練目標或商品政策問題。</p><form id='f'><input id='q' size='60' placeholder='例如：小空間，預算 5000，想做居家重訓'><button>詢問</button></form><pre id='out'></pre><script>f.onsubmit=async e=>{e.preventDefault();let r=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({query:q.value})});let d=await r.json();out.textContent=d.answer+'\\n\\n來源：'+d.sources.join(', ')}</script>"""
