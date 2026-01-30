# Telegram RAG Bot

A simple bot that answers questions using RAG (Retrieval-Augmented Generation) on Telegram.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get bot token from [@BotFather](https://t.me/botfather)** on Telegram

3. **Set environment variable:**
   ```bash
   # Windows
   set TELEGRAM_BOT_TOKEN=your_token_here

   # Linux/Mac
   export TELEGRAM_BOT_TOKEN=your_token_here
   ```

4. **Run the bot:**
   ```bash
   python telegram_rag_bot.py
   ```

## Commands

- `/start` - Welcome message
- `/help` - Show help
- `/ask <question>` - Ask anything about company policies, tech support, office info, or recipes
- `/image` - Image description (coming soon)

## Examples

```
/ask What is the vacation policy?
/ask How do I reset my password?
/ask What are office hours?
/ask How to make cookies?
```

## Requirements

- Python 3.8+
- Telegram bot token
- Internet for initial model download

## What it knows

- Company policies (remote work, vacation, conduct, security)
- Tech support (password reset, VPN, software, email issues)
- Office information (hours, contacts, facilities)
- Simple recipes (cookies, pasta)

The bot uses local AI models and runs completely on your machine.