"""
Hospital AI Agent - FastAPI server with a demo chat UI.
Run:  uvicorn app.server:app --reload --port 8000
Open: http://localhost:8000
"""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="Hospital AI Patient Assistant")


@app.get("/", response_class=HTMLResponse)
async def home():
    return """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hospital AI Assistant</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,'Noto Sans Telugu','Noto Sans Devanagari',sans-serif;background:#f0f4f8;height:100vh;display:flex;flex-direction:column}
.header{background:#0d7c66;color:#fff;padding:1rem 1.5rem}
.header h1{font-size:1.2rem}
.header p{font-size:.8rem;opacity:.9}
.chat{flex:1;overflow-y:auto;padding:1rem;max-width:700px;margin:0 auto;width:100%}
.msg{margin:.75rem 0;display:flex}
.msg.user{justify-content:flex-end}
.bubble{max-width:80%;padding:.75rem 1rem;border-radius:1rem;white-space:pre-wrap;line-height:1.4}
.user .bubble{background:#0d7c66;color:#fff;border-bottom-right-radius:.25rem}
.bot .bubble{background:#fff;color:#1a1a1a;border:1px solid #d1d9e0;border-bottom-left-radius:.25rem}
.token{background:#fef3c7;border:1px solid #f59e0b;padding:.5rem;border-radius:.5rem;margin-top:.5rem;font-weight:600}
.input-area{padding:1rem;background:#fff;border-top:1px solid #d1d9e0;display:flex;gap:.5rem;max-width:700px;margin:0 auto;width:100%}
input{flex:1;padding:.75rem;border:1px solid #d1d9e0;border-radius:.5rem;font-size:1rem}
button{padding:.75rem 1.5rem;background:#0d7c66;color:#fff;border:none;border-radius:.5rem;cursor:pointer;font-weight:600}
.hint{font-size:.75rem;color:#64748b;text-align:center;padding:.5rem}
</style></head><body>
<div class="header">
  <h1>🏥 Gandhi Hospital — AI Patient Assistant</h1>
  <p>Telugu • Hindi • English | Appointments, Info, Navigation</p>
</div>
<div class="chat" id="chat">
  <div class="msg bot"><div class="bubble">నమస్తే! 🙏 How can I help you today? / మీకు ఎలా సహాయం చేయగలను? / मैं आपकी कैसे मदद कर सकता हूँ?</div></div>
</div>
<div class="hint">Try: "నాకు గుండె డాక్టర్ అపాయింట్మెంట్ కావాలి" or "I need a skin doctor appointment"</div>
<div class="input-area">
  <input id="inp" placeholder="Type in Telugu, Hindi, or English..." onkeydown="if(event.key==='Enter')send()">
  <button onclick="send()">Send</button>
</div>
<script>
let history=[];
function addMsg(text,who){
  const chat=document.getElementById('chat');
  const div=document.createElement('div');
  div.className='msg '+who;
  div.innerHTML='<div class="bubble">'+text.replace(/</g,'&lt;')+'</div>';
  chat.appendChild(div);chat.scrollTop=chat.scrollHeight;
}
async function send(){
  const inp=document.getElementById('inp');
  const text=inp.value.trim();if(!text)return;
  addMsg(text,'user');inp.value='';
  history.push({role:'user',content:text});
  addMsg('...','bot');
  const chat=document.getElementById('chat');
  const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:history})});
  const d=await r.json();
  chat.removeChild(chat.lastChild);
  addMsg(d.reply,'bot');
  history.push({role:'assistant',content:d.reply});
}
</script></body></html>"""


@app.post("/chat")
async def chat_endpoint(request: Request):
    from app.agent import chat
    body = await request.json()
    return chat(body.get("messages", []))
