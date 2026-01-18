# Discord Bot

A Discord bot with AI chat (JARVIS persona), quote tracking, refund logging, and dice rolling.

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)

## Setup

1. Install dependencies:
```bash
uv sync
```

2. Create a `.env` file:
```
TOKEN=your_discord_bot_token
OPEN_AI_KEY=your_openai_api_key
```

3. Initialize the data files (if they don't exist):
```bash
mkdir -p data
echo "[]" > data/quotes.json
echo "[]" > data/refunds.json
echo "[]" > data/marcola_pings.json
echo "{}" > data/keywords.json
```

4. Run the bot:
```bash
uv run python main.py
```

## Docker

Build and run:
```bash
docker build -t discord-bot .
docker run -e TOKEN=your_token -e OPEN_AI_KEY=your_key discord-bot
```

## Commands

| Command | Description |
|---------|-------------|
| `/help` | List all commands |
| `/marcola` | List Marcola's @everyone pings |
| `/add_refund <game>` | Log a game refund |
| `/list_refunds` | List all refunds |
| `/add_quote <member> <quote>` | Add a quote |
| `/list_quotes` | List all quotes |
| `/roll <dice>` | Roll D&D dice (d4, d6, d8, d10, d12, d20, d100) |

## Features

- Responds to mentions with GPT-4o-mini (JARVIS persona)
- Reacts to messages based on keywords defined in `keywords.json`
- Tracks @everyone mentions from specific users
