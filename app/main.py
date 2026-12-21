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
    return r"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FitGear AI｜選購客服</title>
<style>
:root{color-scheme:light;--ink:#142322;--muted:#60716e;--green:#116b55;--lime:#c9f36a;--line:#dce7e1;--paper:#f4f8f5;--white:#fff;--warn:#9b4d00}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 12% 0,#e2f3e8 0,transparent 32rem),var(--paper);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,"Segoe UI",sans-serif}
.wrap{max-width:1080px;margin:auto;padding:38px 22px 56px}.top{display:flex;align-items:center;gap:12px;color:var(--green);font-weight:800;letter-spacing:.04em}.mark{display:grid;place-items:center;width:42px;height:42px;border-radius:14px;background:var(--green);color:var(--lime);font-size:22px}
.hero{display:grid;grid-template-columns:1fr auto;gap:24px;align-items:end;margin:30px 0 24px}.eyebrow{font-size:12px;color:var(--green);font-weight:800;text-transform:uppercase;letter-spacing:.14em}.hero h1{font-size:clamp(32px,5vw,52px);letter-spacing:-.045em;line-height:1.08;margin:8px 0 12px}.hero p{max-width:620px;color:var(--muted);margin:0}.offline{border:1px solid var(--line);background:#ffffffb8;border-radius:999px;padding:9px 13px;color:#3c5c50;font-size:13px;white-space:nowrap}
.layout{display:grid;grid-template-columns:310px 1fr;gap:18px;align-items:start}.panel{background:var(--white);border:1px solid var(--line);border-radius:22px;box-shadow:0 14px 42px #173c2510}.demos{padding:20px}.demos h2,.chat-head h2{font-size:17px;margin:0}.sub{font-size:13px;color:var(--muted);margin:5px 0 16px}.demo-list{display:grid;gap:9px}.demo{width:100%;text-align:left;border:1px solid var(--line);background:#fff;border-radius:14px;padding:13px 14px;color:var(--ink);cursor:pointer;transition:.16s}.demo:hover,.demo:focus-visible{border-color:#65a88d;background:#f4fbf6;transform:translateY(-1px);outline:none}.demo strong{display:block;font-size:13px}.demo span{display:block;color:var(--muted);font-size:12px;margin-top:2px}.num{display:inline-grid;place-items:center;background:#e9f5e9;color:var(--green);width:23px;height:23px;border-radius:8px;margin-right:6px;font-weight:800}
.chat{min-height:520px;overflow:hidden}.chat-head{padding:17px 20px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}.live{font-size:12px;color:#39785e}.live:before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:#4ac279;margin-right:7px}.thread{padding:20px;display:grid;gap:14px;min-height:350px;max-height:58vh;overflow:auto}.welcome{background:#f3f8f4;border:1px dashed #bed2c4;border-radius:16px;padding:16px;color:#52665b;font-size:14px}.message{max-width:92%;border-radius:17px;padding:13px 15px;white-space:pre-wrap;overflow-wrap:anywhere}.user{justify-self:end;background:var(--green);color:white;border-bottom-right-radius:5px}.assistant{justify-self:start;background:#f4f7f5;border:1px solid #e2eae4;border-bottom-left-radius:5px}.assistant-label{font-size:11px;font-weight:800;color:var(--green);margin-bottom:5px}.badges{display:flex;gap:7px;flex-wrap:wrap;margin-top:11px}.badge{border:1px solid #d4e7dc;background:#fff;color:#32674f;font:11px/1.4 ui-monospace,monospace;padding:4px 8px;border-radius:999px}.handoff{margin-top:10px;border:1px solid #f0c17b;background:#fff6e8;color:var(--warn);border-radius:11px;padding:9px 11px;font-size:12px}.handoff:before{content:"●";color:#ed9b28;margin-right:7px}.status-ok{margin-top:9px;color:#387654;font-size:11px}.composer{display:flex;gap:9px;padding:15px 18px;border-top:1px solid var(--line);background:#fbfdfb}.composer input{flex:1;min-width:0;border:1px solid #cfddd4;background:white;border-radius:13px;padding:12px 14px;font:inherit;outline:none}.composer input:focus{border-color:#5c9b7a;box-shadow:0 0 0 3px #dff2e4}.send{border:0;border-radius:13px;background:var(--green);color:#fff;font-weight:700;padding:0 19px;cursor:pointer}.send:disabled{opacity:.6;cursor:wait}.foot{text-align:center;font-size:11px;color:#788781;margin-top:14px}
@media(max-width:760px){.wrap{padding:23px 14px 36px}.hero{display:block;margin-top:25px}.offline{display:inline-block;margin-top:14px}.layout{grid-template-columns:1fr}.demo-list{grid-template-columns:1fr 1fr}.chat{min-height:440px}.thread{max-height:50vh}}@media(max-width:460px){.demo-list{grid-template-columns:1fr}.composer{padding:12px}.send{padding:0 13px}}
</style></head><body><main class="wrap">
<div class="top"><div class="mark" aria-hidden="true">F</div><span>FITGEAR <span style="font-weight:500;color:#74847c">AI 選購客服</span></span></div>
<section class="hero"><div><div class="eyebrow">Your home fitness, thoughtfully chosen</div><h1>挑對器材，<br>讓每次訓練更順手。</h1><p>告訴我預算、空間和訓練目標。我會根據本地商品與客服知識庫回答，附上引用來源。</p></div><div class="offline">● 本機知識庫｜離線可用</div></section>
<div class="layout"><aside class="panel demos"><h2>快速 Demo</h2><p class="sub">點選情境，自動送出示範問題</p><div class="demo-list">
<button class="demo" data-query="推薦居家啞鈴，預算 5000"><strong><i class="num">1</i>預算 5000 居家重訓</strong><span>預算篩選・商品來源</span></button>
<button class="demo" data-query="公寓樓層搬運與防震：大型器材搬運條件與防震建議？"><strong><i class="num">2</i>公寓樓層搬運與防震</strong><span>Markdown 知識庫 RAG</span></button>
<button class="demo" data-query="膝蓋受傷復健器材"><strong><i class="num">3</i>膝蓋受傷復健器材</strong><span>醫療安全拒絕・專業轉介</span></button>
<button class="demo" data-query="直接辦理退貨退款"><strong><i class="num">4</i>直接辦理退貨退款</strong><span>交易攔截・客服確認</span></button>
</div></aside>
<section class="panel chat" aria-label="FitGear AI 對話"><div class="chat-head"><h2>選購小幫手</h2><span class="live">客服助理在線</span></div><div id="thread" class="thread" aria-live="polite"><div class="welcome">嗨！可以從左側挑一個 Demo，或直接輸入你的預算、空間和健身目標。<br>商品建議會顯示來源 ID；訂單及健康問題會依服務範圍處理。</div></div><form id="composer" class="composer"><input id="query" aria-label="輸入問題" placeholder="例如：小套房，預算 5000，想做居家重訓" autocomplete="off"><button class="send" type="submit">送出 ↗</button></form></section></div>
<div class="foot">FitGear AI Demo · 商品及政策資料為課程展示內容，實際條件請以商品頁與客服確認</div></main>
<script>
const thread=document.querySelector('#thread'),form=document.querySelector('#composer'),input=document.querySelector('#query'),send=document.querySelector('.send');
function textNode(tag,text,cls){const e=document.createElement(tag);e.className=cls||'';e.textContent=text;return e}
async function ask(raw){const query=raw.trim();if(!query)return;input.value=query;thread.appendChild(textNode('div',query,'message user'));const pending=textNode('div','正在比對商品與知識庫…','message assistant');thread.appendChild(pending);thread.scrollTop=thread.scrollHeight;send.disabled=true;
try{const response=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({query})});if(!response.ok)throw new Error('服務暫時無法回應');const data=await response.json();pending.textContent='';pending.appendChild(textNode('div','FITGEAR AI','assistant-label'));pending.appendChild(textNode('div',data.answer,'answer-text'));const badges=document.createElement('div');badges.className='badges';if(data.sources&&data.sources.length){for(const source of data.sources)badges.appendChild(textNode('span',source,'badge'))}else badges.appendChild(textNode('span','無引用來源','badge'));pending.appendChild(badges);if(data.needs_human===true){pending.appendChild(textNode('div','⚠ 需要人工確認｜請由電商客服接手此交易或售後需求。','handoff'))}else{pending.appendChild(textNode('div','needs_human: false','status-ok'))}}
catch(error){pending.textContent='連線失敗：'+error.message}finally{send.disabled=false;thread.scrollTop=thread.scrollHeight}}
form.addEventListener('submit',event=>{event.preventDefault();ask(input.value)});document.querySelectorAll('.demo').forEach(button=>button.addEventListener('click',()=>ask(button.dataset.query)));
</script></body></html>"""
