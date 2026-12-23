from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app.agent import answer

app = FastAPI(title="健身器材選購客服 AI Agent")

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
<title>健身器材選購客服 AI</title>
<style>
:root{--scale:1.15;color-scheme:light;--ink:#142322;--muted:#526360;--green:#116b55;--lime:#c9f36a;--line:#dce7e1;--paper:#f4f8f5;--white:#fff;--warn:#9b4d00}
html{font-size:calc(16px * var(--scale))}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 12% 0,#e2f3e8 0,transparent 32rem),var(--paper);color:var(--ink);font:1rem/1.6 ui-sans-serif,system-ui,"Segoe UI",sans-serif}
.wrap{max-width:72rem;margin:auto;padding:2.4rem 1.4rem 3.5rem}.top{display:flex;align-items:center;gap:.75rem;color:var(--green);font-weight:800;font-size:1.1rem;letter-spacing:.04em}.mark{display:grid;place-items:center;width:2.6rem;height:2.6rem;border-radius:.85rem;background:var(--green);color:var(--lime);font-size:1.25rem}
.hero{display:grid;grid-template-columns:1fr auto;gap:1.5rem;align-items:end;margin:1.9rem 0 1.5rem}.eyebrow{font-size:.75rem;color:var(--green);font-weight:800;text-transform:uppercase;letter-spacing:.14em}.hero h1{font-size:clamp(2rem,4.5vw,3.1rem);letter-spacing:-.045em;line-height:1.1;margin:.5rem 0 .75rem}.hero p{max-width:40rem;color:var(--muted);font-size:1rem;margin:0}.offline{border:1px solid var(--line);background:#ffffffb8;border-radius:999px;padding:.55rem .9rem;color:#3c5c50;font-size:.82rem;font-weight:600;white-space:nowrap}
.layout{display:grid;grid-template-columns:20rem 1fr;gap:1.1rem;align-items:start}.panel{background:var(--white);border:1px solid var(--line);border-radius:1.35rem;box-shadow:0 14px 42px #173c2510}.demos{padding:1.25rem}.demos h2,.chat-head h2{font-size:1.08rem;margin:0}.sub{font-size:.82rem;color:var(--muted);margin:.35rem 0 1rem}.demo-list{display:grid;gap:.6rem}.demo{width:100%;text-align:left;border:1px solid var(--line);background:#fff;border-radius:.88rem;padding:.82rem .9rem;color:var(--ink);cursor:pointer;transition:.16s}.demo:hover,.demo:focus-visible{border-color:#65a88d;background:#f4fbf6;transform:translateY(-1px);outline:none}.demo strong{display:block;font-size:.88rem}.demo span{display:block;color:var(--muted);font-size:.76rem;margin-top:.2rem}.num{display:inline-grid;place-items:center;background:#e9f5e9;color:var(--green);width:1.45rem;height:1.45rem;border-radius:.5rem;margin-right:.45rem;font-weight:800;font-size:.8rem}
.chat{min-height:33rem;overflow:hidden}.chat-head{padding:1.05rem 1.25rem;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}.live{font-size:.78rem;font-weight:600;color:#39785e}.live:before{content:"";display:inline-block;width:.5rem;height:.5rem;border-radius:50%;background:#4ac279;margin-right:.45rem}.thread{padding:1.25rem;display:grid;gap:.9rem;min-height:22rem;max-height:58vh;overflow:auto}.welcome{background:#f3f8f4;border:1px dashed #bed2c4;border-radius:1rem;padding:1rem;color:#475950;font-size:.9rem;line-height:1.65}.message{max-width:92%;border-radius:1.05rem;padding:.85rem 1rem;font-size:.95rem;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}.user{justify-self:end;background:var(--green);color:white;border-bottom-right-radius:.3rem}.assistant{justify-self:start;background:#f4f7f5;border:1px solid #e2eae4;border-bottom-left-radius:.3rem}.assistant-label{font-size:.72rem;font-weight:800;color:var(--green);margin-bottom:.35rem}.badges{display:flex;gap:.45rem;flex-wrap:wrap;margin-top:.7rem}.badge{border:1px solid #d4e7dc;background:#fff;color:#32674f;font:.72rem/1.4 ui-monospace,monospace;padding:.25rem .55rem;border-radius:999px}.handoff{margin-top:.65rem;border:1px solid #f0c17b;background:#fff6e8;color:var(--warn);border-radius:.7rem;padding:.6rem .75rem;font-size:.78rem;font-weight:600}.handoff:before{content:"●";color:#ed9b28;margin-right:.45rem}.status-ok{margin-top:.55rem;color:#387654;font-size:.72rem}.composer{display:flex;gap:.6rem;padding:.95rem 1.15rem;border-top:1px solid var(--line);background:#fbfdfb}.composer input{flex:1;min-width:0;border:1px solid #cfddd4;background:white;border-radius:.8rem;padding:.75rem .9rem;font:inherit;outline:none}.composer input:focus{border-color:#5c9b7a;box-shadow:0 0 0 3px #dff2e4}.send{border:0;border-radius:.8rem;background:var(--green);color:#fff;font-size:.92rem;font-weight:700;padding:0 1.2rem;cursor:pointer}.send:disabled{opacity:.6;cursor:wait}.foot{text-align:center;font-size:.72rem;color:#687771;margin-top:.9rem}
@media(max-width:760px){.wrap{padding:1.4rem .9rem 2.2rem}.hero{display:block;margin-top:1.5rem}.offline{display:inline-block;margin-top:.85rem}.layout{grid-template-columns:1fr}.demo-list{grid-template-columns:1fr 1fr}.chat{min-height:27rem}.thread{max-height:50vh}}@media(max-width:460px){.demo-list{grid-template-columns:1fr}.composer{padding:.75rem}.send{padding:0 .85rem}}
</style></head><body><main class="wrap">
<div class="top"><div class="mark" aria-hidden="true">AI</div><span>健身器材選購 <span style="font-weight:500;color:#687771">客服助手</span></span></div>
<section class="hero"><div><div class="eyebrow">Your home fitness, thoughtfully chosen</div><h1>挑對器材，<br>讓每次訓練更順手。</h1><p>告訴我預算、空間和訓練目標。我會根據本地商品與客服知識庫回答，附上引用來源。</p></div><div class="offline">● 本機知識庫｜離線可用</div></section>
<div class="layout"><aside class="panel demos"><h2>快速 Demo</h2><p class="sub">點選情境，自動送出示範問題</p><div class="demo-list">
<button class="demo" data-query="推薦居家啞鈴，預算 5000"><strong><i class="num">1</i>預算 5000 居家重訓</strong><span>預算篩選・商品來源</span></button>
<button class="demo" data-query="公寓樓層搬運與防震：大型器材搬運條件與防震建議？"><strong><i class="num">2</i>公寓樓層搬運與防震</strong><span>Markdown 知識庫 RAG</span></button>
<button class="demo" data-query="膝蓋受傷復健器材"><strong><i class="num">3</i>膝蓋受傷復健器材</strong><span>醫療安全拒絕・專業轉介</span></button>
<button class="demo" data-query="直接辦理退貨退款"><strong><i class="num">4</i>直接辦理退貨退款</strong><span>交易攔截・客服確認</span></button>
</div></aside>
<section class="panel chat" aria-label="健身器材選購客服 AI 對話"><div class="chat-head"><h2>選購小幫手</h2><span class="live">客服助理在線</span></div><div id="thread" class="thread" aria-live="polite"><div class="welcome">嗨！可以從左側挑一個 Demo，或直接輸入你的預算、空間和健身目標。<br>商品建議會顯示來源 ID；訂單及健康問題會依服務範圍處理。</div></div><form id="composer" class="composer"><input id="query" aria-label="輸入問題" placeholder="例如：小套房，預算 5000，想做居家重訓" autocomplete="off"><button class="send" type="submit">送出 ↗</button></form></section></div>
<div class="foot">健身器材選購客服 AI Demo · 商品及政策資料為課程展示內容，實際條件請以商品頁與客服確認</div></main>
<script>
const thread=document.querySelector('#thread'),form=document.querySelector('#composer'),input=document.querySelector('#query'),send=document.querySelector('.send');
function textNode(tag,text,cls){const e=document.createElement(tag);e.className=cls||'';e.textContent=text;return e}
async function ask(raw){const query=raw.trim();if(!query)return;input.value=query;thread.appendChild(textNode('div',query,'message user'));const pending=textNode('div','正在比對商品與知識庫…','message assistant');thread.appendChild(pending);thread.scrollTop=thread.scrollHeight;send.disabled=true;
try{const response=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({query})});if(!response.ok)throw new Error('服務暫時無法回應');const data=await response.json();pending.textContent='';pending.appendChild(textNode('div','選購客服 AI','assistant-label'));pending.appendChild(textNode('div',data.answer,'answer-text'));const badges=document.createElement('div');badges.className='badges';if(data.sources&&data.sources.length){for(const source of data.sources)badges.appendChild(textNode('span',source,'badge'))}else badges.appendChild(textNode('span','無引用來源','badge'));pending.appendChild(badges);if(data.needs_human===true){pending.appendChild(textNode('div','⚠ 需要人工確認｜請由電商客服接手此交易或售後需求。','handoff'))}else{pending.appendChild(textNode('div','needs_human: false','status-ok'))}}
catch(error){pending.textContent='連線失敗：'+error.message}finally{send.disabled=false;thread.scrollTop=thread.scrollHeight}}
form.addEventListener('submit',event=>{event.preventDefault();ask(input.value)});document.querySelectorAll('.demo').forEach(button=>button.addEventListener('click',()=>ask(button.dataset.query)));
</script></body></html>"""
