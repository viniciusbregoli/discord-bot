# Discord Bot

A Python bot for a single Discord server. It keeps quotes and game refunds in JSON files, rolls dice and replies in Portuguese when you mention it. Type `/help` for the commands or try `/roll d20`. The bot accepts any die from 2 to 1,000 sides.

## Set up your server

1. Use Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Run `uv sync --frozen` in the repository root.
2. Enable **Message Content Intent** for your bot. In [main.py](main.py), set `GUILD_ID` to your server ID. The bot syncs slash commands to that server on startup.
3. Review the server-specific settings before running. `ID_MARCOLA` selects the member whose mass mentions are counted. The `@everyone` handler also expects a particular custom reaction to exist in the server. Replace its numeric ID in `on_message` with one from your server.
4. Set `TOKEN` for Discord and `OPEN_AI_KEY` for OpenAI in a local `.env` file. Direct mentions send the message text to OpenAI.
5. Review the tracked files in `data/` before inviting the bot. The bot reads keyword reactions from `keywords.json` (an object). Quotes, refunds and mention logs each use a JSON array. Keep live server data out of commits.

Run `uv run python main.py`. The bot writes changes back to the JSON files as commands arrive.

## Docker

The [Dockerfile](Dockerfile) copies `data/` into the image, but [.dockerignore](.dockerignore) excludes that directory. The Docker build will fail at the copy step with this checkout. Use the local command above until the image has a way to initialize its data files.

## Commands

| Command | Description |
|---------|-------------|
| `/help` | List all commands |
| `/marcola` | List Marcola's @everyone pings |
| `/add_refund <game>` | Log a game refund |
| `/list_refunds` | List all refunds |
| `/add_quote <member> <quote>` | Add a quote |
| `/list_quotes` | List all quotes |
| `/roll <dado>` | Roll a die, for example `/roll d20` |
