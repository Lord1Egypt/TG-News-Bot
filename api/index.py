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
    # Renders the 3-step bot setup wizard. BOT_TOKEN is NEVER sent to the browser.
    webhook_url = "https://{}/webhook".format(host)
    has_token = bool(TOKEN)
    ts_style = (
        "background:#0d2818;border:1px solid #238636;color:#3fb950"
        if has_token else
        "background:#2d0000;border:1px solid #b62324;color:#f85149"
    )
    ts_text = "Configured" if has_token else "Not set"
    ts_icon = "OK" if has_token else "MISSING"
    rows = "".join(
        "<tr><td><code>{v}</code></td><td>{d}</td>"
        "<td style='color:{c};font-weight:600'>{r}</td></tr>".format(
            v=v, d=d, r=r,
            c="#3fb950" if r.lower() == "optional" else "#f85149"
        )
        for v, d, r in ENV_VARS
    )
    # Build HTML using string concatenation — avoids CSS { } conflicts with f-strings
    h = ""
    h += "<!DOCTYPE html><html lang='en'>"
    h += "<head><meta charset='UTF-8'>"
    h += "<meta name='viewport' content='width=device-width,initial-scale=1'>"
    h += "<title>" + BOT_EMOJI + " " + BOT_NAME + " Setup</title>"
    h += "<style>"
    h += "*{box-sizing:border-box;margin:0;padding:0}"
    h += "body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0d1117;color:#c9d1d9;padding:32px 16px}"
    h += ".wrap{max-width:780px;margin:auto}"
    h += "header{text-align:center;padding:32px 0 24px}"
    h += "header h1{font-size:2.2rem;color:#f0f6fc;margin-bottom:8px}"
    h += "header p{color:#8b949e;font-size:1rem}"
    h += ".card{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px;margin-bottom:20px}"
    h += ".card h2{font-size:.92rem;color:#8b949e;font-weight:600;text-transform:uppercase;letter-spacing:.06em;margin-bottom:16px;display:flex;align-items:center;gap:10px}"
    h += ".sn{background:#1f6feb;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:700;flex-shrink:0}"
    h += "h3{color:#f0f6fc;font-size:1.05rem;margin:14px 0 8px}"
    h += "p{color:#8b949e;line-height:1.6;margin-bottom:12px}"
    h += ".warn{background:#2d1b00;border:1px solid #bb8009;border-radius:8px;padding:14px;margin:14px 0;color:#e3b341;font-size:.9rem}"
    h += "table{width:100%;border-collapse:collapse;margin:16px 0;font-size:.9rem}"
    h += "th{text-align:left;color:#8b949e;padding:8px 12px;border-bottom:1px solid #30363d;font-weight:600}"
    h += "td{padding:10px 12px;border-bottom:1px solid #21262d;vertical-align:top}"
    h += "td:first-child{font-family:monospace}"
    h += "code{background:#21262d;padding:2px 7px;border-radius:5px;font-family:monospace;font-size:.88rem}"
    h += ".wh{background:#21262d;border:1px solid #30363d;border-radius:8px;padding:12px 16px;margin:14px 0;font-family:monospace;font-size:.9rem;word-break:break-all;color:#79c0ff}"
    h += ".btn{display:inline-flex;align-items:center;gap:8px;padding:11px 22px;border-radius:8px;font-weight:600;font-size:.95rem;cursor:pointer;text-decoration:none;border:none;transition:.15s}"
    h += ".bp{background:#238636;color:#fff} .bp:hover{background:#2ea043}"
    h += ".bs{background:#21262d;color:#c9d1d9;border:1px solid #30363d} .bs:hover{background:#30363d}"
    h += ".bd{background:#b62324;color:#fff} .bd:hover{background:#d1242f}"
    h += ".acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}"
    h += "#result{margin-top:16px;padding:12px 16px;border-radius:8px;display:none}"
    h += ".rok{background:#0d2818;border:1px solid #238636;color:#3fb950}"
    h += ".rerr{background:#2d0000;border:1px solid #b62324;color:#f85149}"
    h += ".badge{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:20px;font-size:.82rem;font-weight:600;margin-top:10px}"
    h += ".badge-ok{background:#0d2818;border:1px solid #238636;color:#3fb950}"
    h += ".badge-err{background:#2d0000;border:1px solid #b62324;color:#f85149}"
    h += "footer{text-align:center;margin-top:48px;padding-bottom:32px;color:#484f58;font-size:.88rem}"
    h += "footer a{color:#58a6ff;text-decoration:none}"
    h += "</style></head>"
    h += "<body><div class='wrap'>"

    # Header
    h += "<header>"
    h += "<h1>" + BOT_EMOJI + " " + BOT_NAME + " Setup</h1>"
    h += "<p>Follow the 3 steps below to get your bot running</p>"
    badge_cls = "badge-ok" if has_token else "badge-err"
    badge_icon = "&#x2705;" if has_token else "&#x274C;"
    h += "<div class='badge " + badge_cls + "'>" + badge_icon + " BOT_TOKEN: " + ts_text + "</div>"
    h += "</header>"

    # Step 1 — Env Vars
    h += "<div class='card'>"
    h += "<h2><span class='sn'>1</span>Add Environment Variables in Vercel</h2>"
    h += "<p>Do this <strong>first</strong>. The webhook button below reads your token <strong>server-side only</strong> &mdash; it is never sent to the browser.</p>"
    h += "<div class='warn'>&#x26A0;&#xFE0F; Without setting your env vars in <strong>Vercel &rarr; Settings &rarr; Environment Variables</strong>, the bot will not respond.</div>"
    h += "<table><tr><th>Variable</th><th>Description</th><th>Status</th></tr>"
    h += rows
    h += "</table>"
    h += "<p style='font-size:.88rem;color:#6e7681'>After adding env vars, click <strong>Redeploy</strong> in Vercel (Deployments &rarr; &hellip; &rarr; Redeploy).</p>"
    h += "</div>"

    # Step 2 — Webhook
    h += "<div class='card'>"
    h += "<h2><span class='sn'>2</span>Register the Webhook</h2>"
    h += "<p>Tell Telegram to forward messages to this deployment. Your <code>BOT_TOKEN</code> is read from Vercel env vars server-side &mdash; <strong>never exposed in the browser</strong>.</p>"
    h += "<div class='wh'>&#x1F310; " + webhook_url + "</div>"
    h += "<div class='acts'>"
    h += "<button class='btn bp' onclick=\"doWH(&quot;set&quot;)\">&#x2705; Set Webhook (start bot)</button>"
    h += "<button class='btn bs' onclick=\"doWH(&quot;info&quot;)\">&#x2139;&#xFE0F; Webhook Info</button>"
    h += "<button class='btn bd' onclick=\"doWH(&quot;delete&quot;)\">&#x1F5D1; Delete Webhook</button>"
    h += "</div><div id='result'></div>"
    h += "</div>"

    # Step 3 — Test
    h += "<div class='card'>"
    h += "<h2><span class='sn'>3</span>Test Your Bot</h2>"
    h += "<p>Send <code>/start</code> to your bot on Telegram. It should reply with the welcome message.</p>"
    h += "<h3>&#x1F4CB; Get your Telegram ID</h3>"
    h += "<p><strong>Method 1:</strong> Send <code>/start</code> to your bot &mdash; the welcome message includes info about getting your ID.</p>"
    h += "<p><strong>Method 2 &mdash; @userinfobot:</strong> Open <code>@userinfobot</code> on Telegram and send any message &mdash; it replies instantly with your user ID.</p>"
    h += "</div>"

    # Footer
    h += "<footer>"
    h += "<p>" + BOT_EMOJI + " " + BOT_NAME + " &middot; <a href='" + GITHUB_REPO + "' target='_blank'>View on GitHub</a></p>"
    h += "<p style='margin-top:6px'>Made with &#x2764;&#xFE0F; by <a href='https://github.com/Lord1Egypt' target='_blank'>Lord1Egypt</a></p>"
    h += "</footer>"
    h += "</div>"  # .wrap

    # Inline JS — async webhook registration
    h += "<script>"
    h += "async function doWH(a){"
    h += "const el=document.getElementById('result');"
    h += "el.style.display='block';el.className='';el.textContent='&#x23F3; Working\u2026';"
    h += "try{"
    h += "const r=await fetch('/setup?action='+a);"
    h += "const d=await r.json();"
    h += "el.className=d.ok?'rok':'rerr';"
    h += "el.textContent=d.ok?'\u2705 '+d.message:'\u274C '+d.message;"
    h += "}catch(e){el.className='rerr';el.textContent='\u274C '+e.message;}}"
    h += "</script>"
    h += "</body></html>"
    return h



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
