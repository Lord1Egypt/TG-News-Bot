import os
import requests
import xml.etree.ElementTree as ET
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"

RSS_SOURCES = {
    "bbc": ("BBC News", "http://feeds.bbci.co.uk/news/rss.xml"),
    "reuters": ("Reuters", "https://feeds.reuters.com/reuters/topNews"),
    "cnn": ("CNN", "http://rss.cnn.com/rss/edition.rss"),
    "techcrunch": ("TechCrunch", "https://techcrunch.com/feed/"),
    "aljazeera": ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
    "guardian": ("The Guardian", "https://www.theguardian.com/world/rss"),
    "nasa": ("NASA", "https://www.nasa.gov/rss/dyn/breaking_news.rss"),
    "hacker": ("Hacker News", "https://news.ycombinator.com/rss"),
    "crypto": ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    "sports": ("ESPN", "https://www.espn.com/espn/rss/news"),
}

HELP_TEXT = (
    "📰 *News Bot — Commands*\n\n"
    "`/top` — Top world headlines (BBC)\n"
    "`/news <source>` — News from a specific source\n"
    "`/sources` — List all available sources\n\n"
    "✅ *Available Sources:*\n"
    + "\n".join(f"• `{k}` — {v[0]}" for k, v in RSS_SOURCES.items()) +
    "\n\n*Example:* `/news techcrunch`"
)


def send(chat_id, text, parse_mode="Markdown"):
    requests.post(f"{API}/sendMessage", json={
        "chat_id": chat_id, "text": text,
        "parse_mode": parse_mode, "disable_web_page_preview": True,
    }, timeout=10)


def action(chat_id):
    requests.post(f"{API}/sendChatAction", json={"chat_id": chat_id, "action": "typing"}, timeout=5)


def fetch_rss(url, limit=8):
    headers = {"User-Agent": "Mozilla/5.0 TelegramBot/1.0"}
    r = requests.get(url, headers=headers, timeout=12)
    root = ET.fromstring(r.content)
    items = []
    for item in root.findall(".//item")[:limit]:
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        desc = item.findtext("description", "").strip()
        if title and link:
            items.append({"title": title, "link": link, "desc": desc})
    return items


def escape_md(text):
    for ch in ["_", "*", "[", "]"]:
        text = text.replace(ch, "\\" + ch)
    return text


def process(update):
    msg = update.get("message") or update.get("edited_message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    if not text:
        return

    parts = text.split(maxsplit=1)
    cmd = parts[0].lstrip("/").split("@")[0].lower()
    arg = parts[1].strip().lower() if len(parts) > 1 else ""

    if cmd == "start":
        send(chat_id, "👋 Welcome to *News Bot*!\n\nStay informed with top headlines from trusted sources.\n\n" + HELP_TEXT)
        return

    if cmd == "help":
        send(chat_id, HELP_TEXT)
        return

    if cmd == "sources":
        lines = ["📡 *Available News Sources*\n"]
        for k, (name, url) in RSS_SOURCES.items():
            lines.append(f"• `{k}` — {name}")
        lines.append("\n_Use: /news <source>_")
        send(chat_id, "\n".join(lines))
        return

    if cmd in ("top", "news"):
        source = arg if arg and arg in RSS_SOURCES else "bbc"
        if cmd == "news" and arg and arg not in RSS_SOURCES:
            send(chat_id, f"❌ Source `{arg}` not found.\n\nAvailable: " + ", ".join(f"`{k}`" for k in RSS_SOURCES))
            return
        action(chat_id)
        name, url = RSS_SOURCES[source]
        try:
            items = fetch_rss(url)
            if not items:
                send(chat_id, "❌ Could not fetch news right now. Try again later.")
                return
            lines = [f"📰 *{name} — Top Stories*\n"]
            for i, item in enumerate(items, 1):
                title = escape_md(item["title"][:100])
                lines.append(f"{i}\\. [{title}]({item['link']})")
            send(chat_id, "\n".join(lines))
        except Exception as e:
            send(chat_id, f"❌ Error fetching news: `{str(e)[:200]}`")
        return


BOT_NAME = "TG News Bot"
BOT_EMOJI = "📰"
GITHUB_REPO = "https://github.com/Lord1Egypt/TG-News-Bot"
ENV_VARS = [('BOT_TOKEN', 'Your token from @BotFather', 'REQUIRED')]


def setup_page_html(host):
    webhook_url = f"https://{host}/webhook"
    has_token = bool(TOKEN)
    rows = "".join(f"<tr><td><code>{v}</code></td><td>{d}</td><td style=\'color:#f85149;font-weight:600\'>{r}</td></tr>" for v, d, r in ENV_VARS)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{BOT_EMOJI} {BOT_NAME} Setup</title>
<style>*{box-sizing:border-box;margin:0;padding:0}body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0d1117;color:#c9d1d9;padding:32px 16px}
.wrap{max-width:780px;margin:auto}header{text-align:center;padding:32px 0 24px}header h1{font-size:2.2rem;color:#f0f6fc;margin-bottom:8px}
.card{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px;margin-bottom:20px}
.card h2{font-size:.95rem;color:#8b949e;font-weight:600;text-transform:uppercase;letter-spacing:.05em;margin-bottom:16px;display:flex;align-items:center;gap:10px}
.sn{background:#1f6feb;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:700;flex-shrink:0}
p{color:#8b949e;line-height:1.6;margin-bottom:12px}.warn{background:#2d1b00;border:1px solid #bb8009;border-radius:8px;padding:14px;margin:14px 0;color:#e3b341;font-size:.9rem}
table{width:100%;border-collapse:collapse;margin:16px 0;font-size:.9rem}th{text-align:left;color:#8b949e;padding:8px 12px;border-bottom:1px solid #30363d;font-weight:600}
td{padding:10px 12px;border-bottom:1px solid #21262d;vertical-align:top}code{background:#21262d;padding:2px 7px;border-radius:5px;font-family:monospace;font-size:.88rem}
.wh{background:#21262d;border:1px solid #30363d;border-radius:8px;padding:12px 16px;margin:14px 0;font-family:monospace;font-size:.9rem;word-break:break-all;color:#79c0ff}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 22px;border-radius:8px;font-weight:600;font-size:.95rem;cursor:pointer;text-decoration:none;border:none;transition:.2s}
.bp{background:#238636;color:#fff}.bp:hover{background:#2ea043}.bs{background:#21262d;color:#c9d1d9;border:1px solid #30363d}.bs:hover{background:#30363d}
.bd{background:#b62324;color:#fff}.bd:hover{background:#d1242f}.acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
#result{margin-top:16px;padding:12px 16px;border-radius:8px;display:none}
.rok{background:#0d2818;border:1px solid #238636;color:#3fb950}.rerr{background:#2d0000;border:1px solid #b62324;color:#f85149}
footer{text-align:center;margin-top:48px;color:#484f58;font-size:.88rem}footer a{color:#58a6ff;text-decoration:none}
.ts{padding:4px 10px;border-radius:12px;font-size:.8rem;font-weight:600;{'background:#0d2818;border:1px solid #238636;color:#3fb950' if has_token else 'background:#2d0000;border:1px solid #b62324;color:#f85149'}}</style></head>
<body><div class="wrap"><header><h1>{BOT_EMOJI} {BOT_NAME} Setup</h1><p>Follow the 3 steps below to get your bot running</p>
<p style="margin-top:8px">BOT_TOKEN: <span class="ts">{'✅ Configured' if has_token else '❌ Not set'}</span></p></header>
<div class="card"><h2><span class="sn">1</span>Add Environment Variables in Vercel</h2>
<p>Do this <strong>first</strong>. Add env vars in Vercel so the bot can send replies.</p>
<div class="warn">⚠️ Without setting your env vars in Vercel → Settings → Environment Variables, the bot will not respond.</div>
<table><tr><th>Variable</th><th>Description</th><th>Status</th></tr>{rows}</table>
<p style="font-size:.88rem">After adding env vars, click <strong>Redeploy</strong> in Vercel (Deployments → ⋯ → Redeploy).</p></div>
<div class="card"><h2><span class="sn">2</span>Register the Webhook</h2>
<p>Click Set Webhook to tell Telegram to forward messages to this deployment.</p>
<div class="wh">🌐 {webhook_url}</div>
<div class="acts">
<button class="btn bp" onclick="doWH('set')">✅ Set Webhook</button>
<button class="btn bs" onclick="doWH('info')">ℹ️ Info</button>
<button class="btn bd" onclick="doWH('delete')">🗑 Delete</button>
</div><div id="result"></div></div>
<div class="card"><h2><span class="sn">3</span>Test Your Bot</h2>
<p>Send <code>/start</code> to your bot on Telegram. It should reply with the welcome message.</p>
<p>Need your Telegram ID? Open <code>@userinfobot</code> on Telegram — it replies with your ID instantly.</p></div>
<footer><p>{BOT_EMOJI} {BOT_NAME} · <a href="{GITHUB_REPO}" target="_blank">GitHub</a></p>
<p style="margin-top:6px">Made with ❤️ by <a href="https://github.com/Lord1Egypt" target="_blank">Lord1Egypt</a></p></footer>
</div><script>
async function doWH(a){const el=document.getElementById('result');el.style.display='block';el.className='';el.textContent='⏳ Working…';
try{const r=await fetch('/setup?action='+a);const d=await r.json();el.className=d.ok?'rok':'rerr';el.textContent=d.ok?'✅ '+d.message:'❌ '+d.message;}
catch(e){el.className='rerr';el.textContent='❌ '+e.message;}}
</script></body></html>"""


@app.route("/", methods=["GET"])
def home():
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    return setup_page_html(host)


@app.route("/setup", methods=["GET"])
def setup():
    if not TOKEN:
        return jsonify({"ok": False, "message": "BOT_TOKEN not configured. Add it in Vercel → Settings → Environment Variables, then Redeploy."})
    action_type = request.args.get("action", "set")
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    wh = f"https://{host}/webhook"
    try:
        if action_type == "set":
            r = requests.get(f"{API}/setWebhook", params={"url": wh}, timeout=10).json()
            return jsonify({"ok": r.get("ok", False), "message": f"Webhook set to {wh}" if r.get("ok") else str(r.get("description", r))})
        elif action_type == "delete":
            r = requests.get(f"{API}/deleteWebhook", timeout=10).json()
            return jsonify({"ok": r.get("ok", False), "message": "Webhook deleted" if r.get("ok") else str(r)})
        elif action_type == "info":
            r = requests.get(f"{API}/getWebhookInfo", timeout=10).json()
            info = r.get("result", {})
            return jsonify({"ok": True, "message": f"URL: {info.get('url', 'none')} | Pending: {info.get('pending_update_count', 0)}"})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})
    return jsonify({"ok": False, "message": "Unknown action"})


@app.route("/webhook", methods=["POST"])
def webhook():
    u = request.get_json(silent=True)
    if u:
        try:
            process(u)
        except Exception:
            pass
    return jsonify({"ok": True})


handler = app
