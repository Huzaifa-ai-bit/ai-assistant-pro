import datetime
import os
import re
import requests
from flask import Flask, request, jsonify
import sympy as sp

app = Flask(__name__)
CREATOR = "Mohammed Huzaifa Noorulhaq Khan"

def solve_math(text):
    q = text.lower().strip().rstrip("?")
    x = sp.Symbol("x")
    try:
        if "derivative of" in q or "differentiate" in q:
            expr = re.sub(r".*(derivative of|differentiate)\s*", "", q)
            expr = re.sub(r"(\d)(x)", r"\1*\2", expr.replace("^", "**"))
            return f"Derivative: {str(sp.diff(sp.sympify(expr), x)).replace('**', '^').replace('*', '')}"
        if "integrate" in q or "integral of" in q:
            expr = re.sub(r".*(integrate|integral of)\s*", "", q)
            expr = re.sub(r"(\d)(x)", r"\1*\2", expr.replace("^", "**"))
            return f"Integral: {str(sp.integrate(sp.sympify(expr), x)).replace('**', '^').replace('*', '')} + C"
        if "=" in q and "x" in q:
            clean = re.sub(r"^(solve|quadratic|find)\s+", "", q)
            lhs, rhs = clean.split("=", 1)
            lhs = re.sub(r"(\d)(x)", r"\1*\2", lhs.replace("^", "**"))
            rhs = re.sub(r"(\d)(x)", r"\1*\2", rhs.replace("^", "**"))
            sols = sp.solve(sp.Eq(sp.sympify(lhs), sp.sympify(rhs)), x)
            if sols:
                return "Solution: " + ", ".join([f"x = {s}" for s in sols])
        calc = re.sub(r"^(what is|calculate|evaluate|find)\s+", "", q)
        calc = calc.replace("×", "*").replace("÷", "/").replace("^", "**")
        if re.fullmatch(r"[0-9+\-*/().\s sqrt sin cos tan log pi e]+", calc) and any(c.isdigit() for c in calc):
            return f"Answer = {sp.N(sp.sympify(calc), 8)}"
    except Exception:
        pass
    return None

def chat_logic(text, lang):
    q = text.lower().strip().rstrip("?!.")
    if any(k in q for k in ["who made", "who created", "creator", "developer", "huzaifa", "किसने बनाया", "कोणी बनवले", "کس نے بنایا"]):
        if lang == "hi":
            return f"मुझे {CREATOR} ने बनाया है, भाई!"
        if lang == "mr":
            return f"मला {CREATOR} यांनी बनवले आहे, मित्रा!"
        if lang == "ur":
            return f"مجھے {CREATOR} نے بنایا ہے، بھائی!"
        return f"I was created by {CREATOR}, bro!"
    if any(k in q for k in ["who are you", "your name", "तुम्हारा नाम", "तुझे नाव", "تمہارا نام"]):
        return f"I am Buddy Pro 3.0, created by {CREATOR}."
    if q in ["time", "date", "what time is it", "what is the date"]:
        ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
        return ist_now.strftime("It is %I:%M %p IST on %A, %d %B %Y, bro!")
    if q in ["hi", "hello", "hey", "yo", "namaste", "namaskar", "salam"]:
        return "Yo bro! Ask me any encyclopedia question or tough math!"
    return None

def wiki_search(query, lang="en"):
    clean = re.sub(r"^(who is|who was|what is|what are|tell me about|explain|define|how do|how does)\s+", "", query.strip(), flags=re.I).rstrip("?").strip() or query.strip()
    headers = {"User-Agent": "BuddyPro3Web/3.0"}
    for lg in ([lang, "en"] if lang != "en" else ["en"]):
        try:
            url = f"https://{lg}.wikipedia.org/w/api.php"
            r1 = requests.get(url, params={"action": "query", "list": "search", "srsearch": clean, "srlimit": 1, "format": "json"}, headers=headers, timeout=6).json()
            hits = r1.get("query", {}).get("search", [])
            if not hits:
                continue
            title = hits[0]["title"]
            r2 = requests.get(url, params={"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "redirects": 1, "titles": title, "format": "json"}, headers=headers, timeout=6).json()
            ext = next(iter(r2.get("query", {}).get("pages", {}).values())).get("extract", "").strip()
            if ext:
                return f"{title}:\n" + ". ".join(ext.split(". ")[:3]) + "."
        except Exception:
            pass
    return "No exact encyclopedia match found, bro! Check spelling or rephrase."

PAGE = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1'>"
    "<title>Buddy Pro 3.0 - Mohammed Huzaifa Noorulhaq Khan</title><style>"
    "*{box-sizing:border-box;margin:0;padding:0;font-family:sans-serif}"
    "body{background:#0b1021;color:#fff;display:flex;justify-content:center;align-items:center;height:100dvh;padding:6px}"
    ".app{width:100%;max-width:520px;height:100%;max-height:92dvh;background:#141c33;border-radius:20px;border:1px solid #2d3b66;display:flex;flex-direction:column;overflow:hidden}"
    ".top{background:linear-gradient(90deg,#3b82f6,#8b5cf6);padding:12px;text-align:center;position:relative}"
    "#clr{position:absolute;right:12px;top:12px;background:rgba(0,0,0,.3);padding:5px 9px;border-radius:10px;border:none;color:#fff;cursor:pointer}"
    ".msgs{flex:1;padding:14px;overflow-y:auto;display:flex;flex-direction:column;gap:10px}"
    ".msg{max-width:85%;padding:10px 14px;border-radius:14px;font-size:.92rem;line-height:1.4;white-space:pre-line}"
    ".user{align-self:flex-end;background:#3b82f6}.bot{align-self:flex-start;background:#1f2a48;border:1px solid #324270}"
    ".chips{display:flex;gap:6px;padding:8px 12px;overflow-x:auto;background:#0f1629}"
    ".chip{background:#1f2a48;color:#93c5fd;border:1px solid #3b82f6;padding:5px 10px;border-radius:14px;font-size:.75rem;white-space:nowrap;cursor:pointer}"
    ".bar{display:flex;padding:10px;background:#0d1324;gap:6px}"
    "input{flex:1;padding:10px 14px;border-radius:20px;border:1px solid #334155;background:#1e293b;color:#fff;outline:none;font-size:16px}"
    ".bar button{padding:10px 12px;border:none;border-radius:20px;background:#3b82f6;color:#fff;font-weight:bold;cursor:pointer}"
    "#vtog{background:#10b981}#vtog.off,#mic.on{background:#ef4444}</style></head><body>"
    "<div class='app'><div class='top'><button id='clr'>🗑️</button><h1>⚡ Buddy Pro 3.0</h1>"
    "<p style='font-size:.75rem'>Created by Mohammed Huzaifa Noorulhaq Khan</p>"
    "<p style='font-size:.75rem;color:#000;font-weight:bold'>Buddy can make mistakes</p></div>"
    "<div class='msgs' id='msgs'></div><div class='chips'>"
    "<div class='chip' onclick=\"qk('Who is Chhatrapati Shivaji Maharaj?')\">Shivaji Maharaj</div>"
    "<div class='chip' onclick=\"qk('Solve x^2 - 5x + 6 = 0')\">Solve x²-5x+6=0</div>"
    "<div class='chip' onclick=\"qk('Derivative of 6x^4')\">Derivative 6x⁴</div>"
    "<div class='chip' onclick=\"qk('Who created you?')\">Creator</div></div>"
    "<div class='bar'><input id='inp' placeholder='Ask encyclopedia or math...'>"
    "<button id='send'>Send</button><button id='mic'>🎤</button><button id='vtog'>🔊</button></div></div>"
    "<script>"
    "const msgs=document.getElementById('msgs'),inp=document.getElementById('inp'),send=document.getElementById('send'),mic=document.getElementById('mic'),vtog=document.getElementById('vtog'),clr=document.getElementById('clr');"
    "let vOn=true;"
    "function detectLang(t){for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);if(c>=1536&&c<=1791)return'ur';if(c>=2304&&c<=2431)return(t.includes('आहे')||t.includes('काय'))?'mr':'hi'}return'en'}"
    "function speak(t,lg){if(!vOn||!('speechSynthesis'in window))return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t.replace(/[*#⚡]/g,''));u.lang=lg==='hi'?'hi-IN':lg==='mr'?'mr-IN':lg==='ur'?'ur-PK':'en-IN';speechSynthesis.speak(u)}"
    "vtog.onclick=()=>{vOn=!vOn;vtog.textContent=vOn?'🔊':'🔇';vtog.classList.toggle('off',!vOn);if(!vOn)speechSynthesis.cancel()};"
    "const SR=window.SpeechRecognition||window.webkitSpeechRecognition;let rec=SR?new SR():null;"
    "if(rec){rec.onstart=()=>mic.classList.add('on');rec.onend=()=>mic.classList.remove('on');rec.onresult=e=>{inp.value=e.results[0][0].transcript;run()}}"
    "mic.onclick=()=>{if(rec)try{rec.start()}catch(e){}};"
    "function add(t,r,s=true){const d=document.createElement('div');d.className='msg '+r;d.textContent=t;msgs.appendChild(d);msgs.scrollTop=msgs.scrollHeight;if(s)localStorage.setItem('bp3_m',msgs.innerHTML);return d}"
    "clr.onclick=()=>{localStorage.removeItem('bp3_m');msgs.innerHTML='';add('Chat cleared, bro!','bot')};"
    "if(localStorage.getItem('bp3_m'))msgs.innerHTML=localStorage.getItem('bp3_m');else add('Yo bro! I am Buddy Pro 3.0, created by Mohammed Huzaifa Noorulhaq Khan. Ask me anything!','bot');"
    "function qk(t){inp.value=t;run()}send.onclick=run;inp.onkeypress=e=>{if(e.key==='Enter')run()};"
    "async function run(){const t=inp.value.trim();if(!t)return;inp.value='';add(t,'user');const tp=add('Thinking... ⚡','bot',false),lg=detectLang(t);"
    "try{const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:t,lang:lg})});"
    "if(!r.ok)throw new Error('HTTP '+r.status);"
    "const d=await r.json();tp.remove();add(d.reply,'bot');speak(d.reply,lg)}catch(e){tp.textContent='Error: '+e.message}}"
    "</script></body></html>"
)

@app.route("/")
def index():
    return PAGE

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(force=True, silent=True) or {}
        msg = data.get("message", "").strip()
        lang = data.get("lang", "en")
        if not msg:
            return jsonify({"reply": "Say something first, bro!"})
        ans = solve_math(msg) or chat_logic(msg, lang) or wiki_search(msg, lang)
        return jsonify({"reply": ans})
    except Exception as e:
        return jsonify({"reply": f"Server Error: {str(e)}"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port)
