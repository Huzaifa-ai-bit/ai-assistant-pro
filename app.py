import os
import re
import json
import sympy as sp
import requests
from flask import Flask, request, Response, jsonify, render_template
from duckduckgo_search import DDGS

app = Flask(__name__)

# Reads your API key safely from Render's Environment Variables
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
MODEL_NAME = "openai/gpt-oss-120b"
CREATOR_NAME = "Mohammed Huzaifa Noorulhaq Khan"
# =================================================

chat_history = [
    {
        "role": "system",
        "content": (
            f"You are a highly intelligent, fast, and helpful AI assistant created by {CREATOR_NAME}. "
            f"Whenever anyone asks who created you, who made you, who built you, or who your owner is, "
            f"proudly state that you were created by {CREATOR_NAME}. "
            "Use clean Markdown formatting (bolding, bullet points, code blocks)."
        )
    }
]

def check_creator(query):
    keys = [
        "who created", "who made", "who built", "who developed",
        "your creator", "your developer", "your owner", "creator", "developer"
    ]
    if any(k in query.lower() for k in keys):
        return (
            f"### Creator Information\n\n"
            f"I was created and developed by **{CREATOR_NAME}**.\n\n"
            f"* **Architect & Developer:** {CREATOR_NAME}\n"
            f"* **AI Engine:** Groq High-Speed Streaming + SymPy Math + Live Web Search"
        )
    return None

def solve_math(query):
    c = query.lower().replace("calculate", "").replace("solve", "").strip()
    if re.fullmatch(r"[0-9+\-*/().^x=a-z\s]+", c) and any(op in c for op in "+-*/^"):
        try:
            expr = c.replace("^", "**")
            if "=" in expr:
                lhs, rhs = expr.split("=", 1)
                sol = sp.solve(sp.sympify(lhs) - sp.sympify(rhs), sp.Symbol("x"))
                return f"SymPy Exact Solution: x = {sol}"
            return f"SymPy Exact Calculation: {sp.simplify(sp.sympify(expr))}"
        except Exception:
            return None
    return None

def search_web(query):
    triggers = ["news", "today", "current", "latest", "weather", "price", "score", "2026"]
    if any(w in query.lower() for w in triggers):
        try:
            with DDGS() as ddgs:
                res = list(ddgs.text(query, max_results=3))
                if res:
                    return "Live Web Search Results:\n" + "\n".join([f"- {r['title']}: {r['body']}" for r in res])
        except Exception:
            return None
    return None
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Pro - Mohammed Huzaifa Noorulhaq Khan</title>
<script src="https://jsdelivr.net"></script>
<style>
body{font-family:system-ui,-apple-system,sans-serif;background:#131314;color:#e3e3e3;margin:0;display:flex;flex-direction:column;height:100vh}
header{background:#1e1f20;padding:14px 24px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #333}
h2{margin:0;font-size:1.15rem;color:#a8c7fa} small{color:#9aa0a6}
button{background:#333537;color:#e3e3e3;border:1px solid #444;padding:8px 14px;border-radius:6px;cursor:pointer}
button:hover{background:#444746}
.cbtn{background:#1a3353;color:#a8c7fa;border-color:#3b6ba5}
#chat{flex:1;overflow-y:auto;padding:20px;max-width:850px;width:100%;margin:0 auto;box-sizing:border-box}
.msg{margin-bottom:16px;line-height:1.6;padding:14px 18px;border-radius:12px;max-width:85%;word-wrap:break-word}
.user{background:#2b2d30;margin-left:auto}
.bot{background:#1e1f20;border:1px solid #2e3033;margin-right:auto}
.bot pre{background:#0d0d0d;padding:12px;border-radius:8px;overflow-x:auto}
.bot code{font-family:monospace;color:#8ab4f8}
.badge{font-size:0.75rem;color:#8ab4f8;display:block;margin-bottom:6px;font-weight:bold}
#bar{background:#1e1f20;padding:15px;border-top:1px solid #333;display:flex;justify-content:center}
.wrap{max-width:850px;width:100%;display:flex;gap:10px}
input{flex:1;background:#2b2d30;border:1px solid #444;color:#fff;padding:14px;border-radius:24px;font-size:1rem;outline:none}
input:focus{border-color:#a8c7fa}
.sbtn{background:#a8c7fa;color:#062e6f;border:none;padding:0 24px;border-radius:24px;font-weight:bold}
.sbtn:disabled{opacity:0.5}
</style>
</head>
<body>
<header>
  <div><h2>AI Assistant Pro (Streaming)</h2><small>Created by <b>Mohammed Huzaifa Noorulhaq Khan</b></small></div>
  <div><button class="cbtn" onclick="askCreator()">About Creator</button> <button onclick="clearChat()">New Chat</button></div>
</header>
<div id="chat">
  <div class="msg bot">Hello! I am your high-speed AI Assistant created by <b>Mohammed Huzaifa Noorulhaq Khan</b>. Ask me anything!</div>
</div>
<div id="bar">
  <div class="wrap">
    <input id="inp" placeholder="Ask anything..." onkeypress="if(event.key==='Enter')send()">
    <button class="sbtn" id="btn" onclick="send()">Send</button>
  </div>
</div>
<script>
const chat = document.getElementById('chat');
const inp = document.getElementById('inp');
const btn = document.getElementById('btn');

function renderMD(text) {
  return typeof marked !== 'undefined' ? marked.parse(text) : text.replace(/\\n/g, '<br>');
}

function addMsg(text, sender) {
  const d = document.createElement('div');
  d.className = 'msg ' + sender;
  d.innerHTML = sender === 'bot' ? renderMD(text) : text;
  chat.appendChild(d);
  chat.scrollTop = chat.scrollHeight;
  return d;
}

function askCreator() {
  inp.value = "Who created you?";
  send();
}

async function send() {
  const text = inp.value.trim();
  if (!text) return;

  addMsg(text, 'user');
  inp.value = '';
  btn.disabled = true;

  const botDiv = document.createElement('div');
  botDiv.className = 'msg bot';
  botDiv.innerHTML = '<i>Connecting...</i>';
  chat.appendChild(botDiv);

  let fullText = '';
  let badgeHTML = '';

  try {
    const response = await fetch('/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value, { stream: true });
      const lines = chunk.split('\\n');

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const payload = line.slice(6);
          if (payload === '[DONE]') break;
          try {
            const parsed = JSON.parse(payload);
            if (parsed.tool) {
              badgeHTML = `<span class="badge">${parsed.tool}</span>`;
            }
            if (parsed.token) {
              fullText += parsed.token;
              botDiv.innerHTML = badgeHTML + renderMD(fullText);
              chat.scrollTop = chat.scrollHeight;
            }
          } catch (e) {}
        }
      }
    }
  } catch (err) {
    botDiv.innerHTML = '<b>Connection Error:</b> Could not reach Python server.';
  }

  btn.disabled = false;
  inp.focus();
}

async function clearChat() {
  await fetch('/clear', { method: 'POST' });
  chat.innerHTML = '<div class="msg bot">Chat cleared! How can I help you?</div>';
}
</script>
</body>
</html>"""

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/stream", methods=["POST"])
def stream():
    user_msg = request.json.get("message", "").strip()

    def generate():
        if not user_msg:
            yield f"data: {json.dumps({'token': 'Please enter a message.'})}\n\n"
            yield "data: [DONE]\n\n"
            return

        creator_reply = check_creator(user_msg)
        if creator_reply:
            yield f"data: {json.dumps({'tool': 'Creator Verification', 'token': creator_reply})}\n\n"
            yield "data: [DONE]\n\n"
            return

        tools, notes = [], []
        math_res = solve_math(user_msg)
        if math_res:
            notes.append(math_res)
            tools.append("SymPy Math")

        web_res = search_web(user_msg)
        if web_res:
            notes.append(web_res)
            tools.append("Live Web Search")

        if tools:
            yield f"data: {json.dumps({'tool': ' + '.join(tools)})}\n\n"

        prompt = user_msg
        if notes:
            prompt += "\n\n[System Tool Data - Use this to answer accurately]:\n" + "\n".join(notes)

        chat_history.append({"role": "user", "content": prompt})
        recent = [chat_history[0]] + chat_history[-10:]

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": MODEL_NAME,
            "messages": recent,
            "stream": True
        }

        api_endpoint = "https://api.groq.com" + "/openai/v1/chat/completions"
        full_reply = ""
        try:
            with requests.post(api_endpoint, headers=headers, json=payload, stream=True, timeout=60) as r:
                if r.status_code != 200:
                    err_msg = f"**Groq API Error ({r.status_code}):** `{r.text}`"
                    yield f"data: {json.dumps({'token': err_msg})}\n\n"
                    yield "data: [DONE]\n\n"
                    return

                for raw_line in r.iter_lines():
                    if not raw_line:
                        continue
                    line = raw_line.decode("utf-8")
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk_json = json.loads(data_str)
                            delta = chunk_json["choices"][0]["delta"].get("content", "")
                            if delta:
                                full_reply += delta
                                yield f"data: {json.dumps({'token': delta})}\n\n"
                        except Exception:
                            pass

            chat_history.append({"role": "assistant", "content": full_reply})
        except Exception as e:
            yield f"data: {json.dumps({'token': f'**Network Error:** `{e}`'})}\n\n"

        yield "data: [DONE]\n\n"

    return Response(generate(), mimetype="text/event-stream")

@app.route("/clear", methods=["POST"])
def clear():
    global chat_history
    chat_history = [chat_history[0]]
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
