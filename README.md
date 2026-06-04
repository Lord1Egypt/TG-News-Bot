<div align="center">

# 📰 TG News Bot

**Latest headlines from BBC, Reuters, CNN, TechCrunch, Al Jazeera & more**

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-News-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20No%20news%20API%20key%20needed%20%E2%80%94%20uses%20RSS%20feeds.&envLink=https%3A//github.com/Lord1Egypt/TG-News-Bot%23configuration&project-name=tg-news-bot&repository-name=tg-news-bot)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://github.com/Lord1Egypt/TG-News-Bot)
[![RSS](https://img.shields.io/badge/RSS-Powered-FF6600)](https://github.com/Lord1Egypt/TG-News-Bot)
[![Vercel](https://img.shields.io/badge/Vercel-Deploy-000000?logo=vercel)](https://github.com/Lord1Egypt/TG-News-Bot)

</div>

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 📰 10 Sources | BBC, Reuters, CNN, TechCrunch, Al Jazeera, Guardian, NASA, HN, CoinDesk, ESPN |
| ⚡ Real-time | Latest articles via RSS feeds |
| 🌍 World News | International coverage from trusted outlets |
| 💻 Tech News | TechCrunch and Hacker News |
| 🆓 Free | No API key needed — pure RSS |

---

## 🚀 One-Click Deploy

> Click the button — Vercel will ask for your configuration, then deploy instantly.

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-News-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20No%20news%20API%20key%20needed%20%E2%80%94%20uses%20RSS%20feeds.&envLink=https%3A//github.com/Lord1Egypt/TG-News-Bot%23configuration&project-name=tg-news-bot&repository-name=tg-news-bot)

After deploying, visit `https://your-app.vercel.app` to see the setup wizard and register your Telegram webhook.

---

## 🤖 Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/top` | Top world headlines from BBC |
| `/news `<source>`` | News from a specific source |
| `/sources` | List all available news sources |

---

## ⚙️ Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `BOT_TOKEN` | Your token from @BotFather | ✅ REQUIRED |

### Getting your Bot Token
1. Open Telegram → start a chat with [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the token (format: `123456:ABC-DEF1234...`)

---

## 🛠️ Manual Deploy

```bash
git clone https://github.com/Lord1Egypt/TG-News-Bot
cd TG-News-Bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your tokens
```

Deploy with Vercel CLI:
```bash
npm i -g vercel
vercel --prod
```

Then visit `https://your-app.vercel.app` → click **Set Webhook**.

---

## 📁 Project Structure

```
TG-News-Bot/
├── api/
│   ├── __init__.py
│   └── index.py       # Flask webhook handler + setup page
├── requirements.txt
├── runtime.txt        # python-3.11
├── vercel.json        # Vercel build config
└── .env.example
```

---

## ⚠️ Notes

News is fetched via public RSS feeds. Availability depends on each source's feed. Some sources may occasionally be unavailable.

---

<div align="center">

Made with ❤️ by [Lord1Egypt](https://github.com/Lord1Egypt)

⭐ If this bot helped you, star the repo!

</div>
