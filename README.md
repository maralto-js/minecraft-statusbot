# Minecraft StatusBot

[![English](https://img.shields.io/badge/lang-English-2ea44f?style=for-the-badge)](README.md)
[![Português](https://img.shields.io/badge/lang-Portugu%C3%AAs-6e7681?style=for-the-badge)](README.pt-BR.md)

A self-hosted Discord bot that posts a live-updating status embed for your Minecraft server — fully configurable via slash commands, no code editing required.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![discord.py](https://img.shields.io/badge/discord.py-2.3+-5865F2?logo=discord&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Features

- Auto-updating embed (every 30s) showing server status, player count, version and ping
- Lists online players inside the embed
- Updates voice channel names with live player count and online/offline status
- Link buttons below the embed (website, Discord invite, etc.)
- Thumbnail and banner image support
- Proxy-aware: query a backend server directly for accurate internal ping
- Custom display IP — show a different address than the one used to query
- Everything configurable via `/` slash commands — no file editing needed after setup
- Saves all settings automatically to `config.yml`

---

## Preview

> Online state — color, title, description, buttons and images are all customizable.

```
⛵  YOUR SERVER   ·   🟢 ONLINE
The server is up and running. Connect and start playing!

👥 Players      📡 Ping      🗺 Version
  8 / 30         12 ms        1.21.1

🌐 Connection IP
  play.yourserver.com

⚔ Online now
  Player1  ·  Player2  ·  Player3

[ ▶ How to Play ]  [ 💬 Discord ]
```

---

## Requirements

- Python 3.10 or higher
- A Discord bot token ([discord.com/developers](https://discord.com/developers/applications))

---

## Setup

**1. Clone the repository**
```bash
git clone https://github.com/maralto-js/minecraft-statusbot.git
cd minecraft-statusbot
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Create your config file**
```bash
cp config.example.yml config.yml
```
Open `config.yml` and set at minimum:
- `bot_token` — your Discord bot token
- `minecraft_server` — your server address (IP or domain)
- `status_channel_id` — ID of the text channel for the embed

> **Tip:** You can set `status_channel_id` to `0` and use `/setstatus` in Discord after the bot is running.

**4. Invite the bot**

In the Discord Developer Portal, go to **OAuth2 → URL Generator**, select scopes `bot` + `applications.commands`, and enable these permissions:
- View Channels
- Manage Channels *(for voice channel renaming)*
- Send Messages
- Manage Messages
- Read Message History
- Embed Links

**5. Run**
```bash
python bot.py
```

---

## Slash Commands

All commands require the **Manage Server** permission.

| Command | Description |
|---|---|
| `/setstatus [channel]` | Set the text channel for the status embed |
| `/setip <address>` | Change the Minecraft server address (IP or domain) |
| `/setdisplayip [text]` | Set a custom text for the IP field in the embed |
| `/setbackend [address]` | Set backend address for real ping (bypasses proxy) |
| `/setplayerschannel <channel>` | Set voice channel for live player count |
| `/setstatuschannel <channel>` | Set voice channel for online/offline status |
| `/setthumbnail [url]` | Set small image in the top-right corner of the embed |
| `/setbanner [url]` | Set large image at the bottom of the embed |
| `/settext <online\|offline> <title> <description>` | Edit embed title and description |
| `/setinterval <seconds>` | Change update interval (minimum 30s) |
| `/update` | Force an immediate embed update |
| `/config` | Show current configuration |

---

## Free Hosting (24/7)

You don't need to keep your PC on. Deploy for free with:

| Service | Notes | Link |
|---|---|---|
| **Discloud** | Made for Discord bots, free tier, Brazilian servers | [discloud.com](https://discloud.com) |
| **Render** | 750 free hours/month, use background worker type | [render.com](https://render.com) |
| **Oracle Cloud** | Always-free ARM VM, most resources | [cloud.oracle.com](https://cloud.oracle.com) |

### Discloud deployment
1. Fill in your `config.yml`
2. Zip: `bot.py`, `config.yml`, `requirements.txt`, `discloud.config`
3. Upload the `.zip` in the Discloud Discord server with `/app upload`

---

## Configuration reference

All options are documented in [`config.example.yml`](config.example.yml).

Key options:

| Key | Description |
|---|---|
| `minecraft_server` | Server address used to query status |
| `display_ip` | Text shown in the IP field (can differ from `minecraft_server`) |
| `backend_server` | Direct backend address for real ping (optional) |
| `show_proxy_ping` | Show proxy ping even without a backend (default: `false`) |
| `online_color` / `offline_color` | Hex color for each embed state |
| `voice_online_players` | Voice channel name format, supports `{count}` and `{max}` |

---

## License

MIT — free to use, modify and distribute.
