# AI Twitter Reply Bot 🤖

This is an automated bot that scrolls Twitter, finds relevant tweets, and replies to them using AI (Google Gemini).

## ⚠️ Important Warning
**Use at your own risk.** Automated posting can violate Twitter's Terms of Service. This bot includes delays and human-like typing to reduce risk, but do not run it 24/7.

## 🚀 How to Run

1. **Install Python** (if not already installed).
2. **Open a terminal** in this folder.
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   ```
4. **Run the bot:**
   ```bash
   python main.py
   ```
5. **First Run Setup:**
   - It will ask for your **Google Gemini API Key**. (Get one here: https://aistudio.google.com/app/apikey)
   - A browser window will open. **Log in to Twitter manually.**
   - Once logged in, the bot will take over automatically!

## ⚙️ Configuration
You can edit `main.py` to change:
- `MAX_TWEETS_TO_PROCESS`: How many tweets to reply to per session.
- `MIN_READ_TIME`: How long to wait before replying.

## 📝 License
Free to use and modify.
