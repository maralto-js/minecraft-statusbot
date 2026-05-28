import discord
from discord import app_commands
from discord.ext import tasks
from mcstatus import JavaServer
import yaml
import re
from datetime import datetime, timezone

def strip_mc_colors(text: str) -> str:
    return re.sub(r'§.', '', text)

# ── Config ────────────────────────────────────────────────────
with open("config.yml", "r", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

def save_config():
    with open("config.yml", "w", encoding="utf-8") as f:
        yaml.dump(cfg, f, allow_unicode=True, default_flow_style=False)

intents = discord.Intents.default()
client  = discord.Client(intents=intents)
tree    = app_commands.CommandTree(client)

_cached_message: discord.Message | None = None


# ── Buttons ───────────────────────────────────────────────────
class StatusView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        for label_key, url_key in [
            ("button_play_label",    "button_play_url"),
            ("button_discord_label", "button_discord_url"),
            ("button_extra_label",   "button_extra_url"),
        ]:
            label = cfg.get(label_key, "")
            url   = cfg.get(url_key, "")
            if label and url:
                self.add_item(discord.ui.Button(
                    label=label, url=url,
                    style=discord.ButtonStyle.link,
                ))


# ── Embed ────────────────────────────────────────────────────
def build_embed(online, player_count=0, player_max=0, version="", latency=0, backend_latency=None, players=None):
    color = int(cfg["online_color" if online else "offline_color"].lstrip("#"), 16)
    embed = discord.Embed(
        title=cfg["online_title" if online else "offline_title"],
        description=cfg["online_description" if online else "offline_description"],
        color=color,
    )
    if online:
        embed.add_field(name=cfg["field_players"], value=f"**{player_count}** / {player_max}", inline=True)

        # Show ping only when backend is configured — proxy ping is misleading
        if backend_latency is not None:
            embed.add_field(name=cfg["field_ping"], value=f"{backend_latency} ms", inline=True)
        elif cfg.get("show_proxy_ping", False):
            embed.add_field(name=cfg["field_ping"], value=f"{latency} ms", inline=True)

        embed.add_field(name=cfg["field_version"], value=version or "—", inline=True)
        display_ip = cfg.get("display_ip") or cfg["minecraft_server"]
        embed.add_field(name=cfg["field_ip"], value=f"```{display_ip}```", inline=False)
        if players:
            clean = [strip_mc_colors(p) for p in players[:12]]
            names = "  ·  ".join(clean)
            if len(players) > 12:
                names += f"  *+{len(players)-12} more*"
            embed.add_field(name=cfg["field_who"], value=names, inline=False)
    else:
        display_ip = cfg.get("display_ip") or cfg["minecraft_server"]
        embed.add_field(name=cfg["field_ip"], value=f"```{display_ip}```", inline=False)

    if cfg.get("thumbnail_url"):
        embed.set_thumbnail(url=cfg["thumbnail_url"])
    if cfg.get("banner_url"):
        embed.set_image(url=cfg["banner_url"])

    footer_kwargs = {"text": cfg["footer_text"]}
    if cfg.get("footer_icon_url"):
        footer_kwargs["icon_url"] = cfg["footer_icon_url"]
    embed.set_footer(**footer_kwargs)
    embed.timestamp = datetime.now(tz=timezone.utc)
    return embed


# ── Voice channels ───────────────────────────────────────────
async def set_voice(channel_id: int, name: str):
    if not channel_id:
        return
    ch = client.get_channel(channel_id)
    if ch and ch.name != name:
        try:
            await ch.edit(name=name)
        except discord.HTTPException:
            pass


# ── Server query ─────────────────────────────────────────────
def query_server():
    # Query the proxy for player count, version and online status
    try:
        srv = JavaServer.lookup(cfg["minecraft_server"], timeout=5)
        st  = srv.status()
        players = [p.name for p in (st.players.sample or [])]
        proxy_ok = True
        player_count = st.players.online
        player_max   = st.players.max
        version      = st.version.name
        proxy_latency = round(st.latency)
    except Exception as e:
        print(f"[StatusBot] Server unreachable: {e}")
        return False, 0, cfg.get("max_players", 30), "", 0, None, []

    # Query backend directly for real ping (if configured)
    backend_latency = None
    if cfg.get("backend_server"):
        try:
            bsrv = JavaServer.lookup(cfg["backend_server"], timeout=5)
            bst  = bsrv.status()
            backend_latency = round(bst.latency)
        except Exception as e:
            print(f"[StatusBot] Backend unreachable for ping: {e}")

    return proxy_ok, player_count, player_max, version, proxy_latency, backend_latency, players


# ── Update loop ──────────────────────────────────────────────
async def do_update():
    global _cached_message

    channel = client.get_channel(cfg["status_channel_id"])
    if not channel:
        return

    if cfg.get("status_message_id") and _cached_message is None:
        try:
            _cached_message = await channel.fetch_message(cfg["status_message_id"])
        except discord.NotFound:
            _cached_message = None

    online, player_count, player_max, version, proxy_latency, backend_latency, players = query_server()
    embed = build_embed(online, player_count, player_max, version, proxy_latency, backend_latency, players)
    view  = StatusView()

    if _cached_message:
        try:
            await _cached_message.edit(embed=embed, view=view)
        except discord.NotFound:
            _cached_message = None

    if _cached_message is None:
        _cached_message = await channel.send(embed=embed, view=view)
        cfg["status_message_id"] = _cached_message.id
        save_config()
        print(f"[StatusBot] Embed sent (ID {_cached_message.id})")

    p_fmt = cfg["voice_online_players"].format(count=player_count, max=player_max)
    await set_voice(cfg["voice_channel_players"], p_fmt if online else cfg["voice_offline_players"])
    await set_voice(cfg["voice_channel_status"],  cfg["voice_online_status"] if online else cfg["voice_offline_status"])

    ping_info = f"backend {backend_latency}ms" if backend_latency is not None else "no backend"
    state = "🟢 Online" if online else "🔴 Offline"
    print(f"[StatusBot] {state} | {player_count} players | {ping_info} | {datetime.now().strftime('%H:%M:%S')}")


@tasks.loop(seconds=30)
async def update_loop():
    await do_update()


# ── Startup ───────────────────────────────────────────────────
@client.event
async def on_ready():
    await tree.sync()
    print(f"[StatusBot] Ready as {client.user} | Commands synced")
    update_loop.change_interval(seconds=max(30, cfg.get("update_interval", 30)))
    update_loop.start()


# ════════════════════════════════════════════════════════════════
#  SLASH COMMANDS  (require Manage Server permission)
# ════════════════════════════════════════════════════════════════

@tree.command(name="setstatus", description="Set the channel where the status embed will be posted")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(channel="Text channel for the embed. Defaults to the current channel.")
async def cmd_setstatus(interaction: discord.Interaction, channel: discord.TextChannel | None = None):
    global _cached_message
    target = channel or interaction.channel
    cfg["status_channel_id"]  = target.id
    cfg["status_message_id"] = None
    _cached_message = None
    save_config()
    await interaction.response.send_message(f"✅ Status channel set to {target.mention}. Updating...", ephemeral=True)
    await do_update()


@tree.command(name="setip", description="Change the Minecraft server address (IP or domain)")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(address="IP or domain with optional port (e.g. play.server.com or 1.2.3.4:25565)")
async def cmd_setip(interaction: discord.Interaction, address: str):
    cfg["minecraft_server"] = address
    save_config()
    await interaction.response.send_message(f"✅ Server address updated to `{address}`. Updating...", ephemeral=True)
    await do_update()


@tree.command(name="setdisplayip", description="Text shown in the IP field (can differ from the real server address)")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(text="Text to display (e.g. play.server.com). Leave empty to use the real address.")
async def cmd_setdisplayip(interaction: discord.Interaction, text: str | None = None):
    cfg["display_ip"] = text or ""
    save_config()
    shown = text or cfg["minecraft_server"]
    await interaction.response.send_message(f"✅ Display IP set to `{shown}`. Updating...", ephemeral=True)
    await do_update()


@tree.command(name="setbackend", description="Backend server address for real ping (bypasses proxy). Leave empty to remove.")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(address="Backend IP or domain with port (e.g. 1.2.3.4:25566). Leave empty to remove.")
async def cmd_setbackend(interaction: discord.Interaction, address: str | None = None):
    cfg["backend_server"] = address or ""
    save_config()
    if address:
        await interaction.response.send_message(
            f"✅ Backend set to `{address}`.\nPing field now shows direct latency to the backend (bypassing the proxy).",
            ephemeral=True,
        )
    else:
        await interaction.response.send_message("✅ Backend removed. Ping field hidden.", ephemeral=True)
    await do_update()


@tree.command(name="setplayerschannel", description="Set the VOICE channel that shows the live player count")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(channel="Voice channel to update with player count")
async def cmd_setplayerschannel(interaction: discord.Interaction, channel: discord.VoiceChannel):
    cfg["voice_channel_players"] = channel.id
    save_config()
    await interaction.response.send_message(f"✅ Players voice channel set to **{channel.name}**.", ephemeral=True)


@tree.command(name="setstatuschannel", description="Set the VOICE channel that shows online/offline status")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(channel="Voice channel to update with server status")
async def cmd_setstatuschannel(interaction: discord.Interaction, channel: discord.VoiceChannel):
    cfg["voice_channel_status"] = channel.id
    save_config()
    await interaction.response.send_message(f"✅ Status voice channel set to **{channel.name}**.", ephemeral=True)


@tree.command(name="setthumbnail", description="Small image in the top-right corner of the embed. Leave empty to remove.")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(url="Public image URL. Leave empty to remove.")
async def cmd_setthumbnail(interaction: discord.Interaction, url: str | None = None):
    cfg["thumbnail_url"] = url or ""
    save_config()
    embed = discord.Embed(
        description="✅ Thumbnail set. Updating..." if url else "✅ Thumbnail removed.",
        color=0x57F287,
    )
    if url:
        embed.set_thumbnail(url=url)
    await interaction.response.send_message(embed=embed, ephemeral=True)
    await do_update()


@tree.command(name="setbanner", description="Large image at the bottom of the embed. Leave empty to remove.")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(url="Public image URL. Leave empty to remove.")
async def cmd_setbanner(interaction: discord.Interaction, url: str | None = None):
    cfg["banner_url"] = url or ""
    save_config()
    embed = discord.Embed(
        description="✅ Banner set. Updating..." if url else "✅ Banner removed.",
        color=0x57F287,
    )
    if url:
        embed.set_image(url=url)
    await interaction.response.send_message(embed=embed, ephemeral=True)
    await do_update()


@tree.command(name="setinterval", description="Set the update interval in seconds (minimum 30)")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(seconds="Update interval in seconds (minimum 30)")
async def cmd_setinterval(interaction: discord.Interaction, seconds: int):
    if seconds < 30:
        await interaction.response.send_message("❌ Minimum interval is 30 seconds.", ephemeral=True)
        return
    cfg["update_interval"] = seconds
    save_config()
    update_loop.change_interval(seconds=seconds)
    await interaction.response.send_message(f"✅ Update interval set to **{seconds}s**.", ephemeral=True)


@tree.command(name="settext", description="Change the title and description of the online or offline embed")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(
    state="Which state to edit",
    title="Embed title",
    description="Embed description text",
)
@app_commands.choices(state=[
    app_commands.Choice(name="online",  value="online"),
    app_commands.Choice(name="offline", value="offline"),
])
async def cmd_settext(interaction: discord.Interaction, state: str, title: str, description: str):
    cfg[f"{state}_title"]       = title
    cfg[f"{state}_description"] = description
    save_config()
    color = 0x57F287 if state == "online" else 0xED4245
    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_footer(text=f"Preview — {state} embed")
    await interaction.response.send_message(embed=embed, ephemeral=True)
    await do_update()


@tree.command(name="update", description="Force an immediate update of the status embed")
@app_commands.default_permissions(manage_guild=True)
async def cmd_update(interaction: discord.Interaction):
    await interaction.response.send_message("🔄 Updating...", ephemeral=True)
    await do_update()


@tree.command(name="config", description="Show the current StatusBot configuration")
@app_commands.default_permissions(manage_guild=True)
async def cmd_config(interaction: discord.Interaction):
    def ch_fmt(key):
        v = cfg.get(key)
        return f"<#{v}>" if v else "not set"

    embed = discord.Embed(title="⚙ StatusBot Configuration", color=0x5865F2)
    embed.add_field(name="🖥 Server (proxy)",       value=f"`{cfg['minecraft_server']}`",                     inline=False)
    embed.add_field(name="🔧 Backend (real ping)",  value=f"`{cfg.get('backend_server') or 'not set'}`",      inline=False)
    embed.add_field(name="🌐 Display IP",           value=f"`{cfg.get('display_ip') or '(same as server)'}`", inline=False)
    embed.add_field(name="📋 Text channel",          value=ch_fmt("status_channel_id"),                        inline=True)
    embed.add_field(name="👥 Players voice",         value=ch_fmt("voice_channel_players"),                    inline=True)
    embed.add_field(name="🟢 Status voice",          value=ch_fmt("voice_channel_status"),                     inline=True)
    embed.add_field(name="⏱ Interval",              value=f"{cfg.get('update_interval', 30)}s",               inline=True)
    embed.add_field(name="🖼 Thumbnail",             value=cfg.get("thumbnail_url") or "not set",              inline=False)
    embed.add_field(name="🏔 Banner",               value=cfg.get("banner_url") or "not set",                 inline=False)
    if cfg.get("thumbnail_url"):
        embed.set_thumbnail(url=cfg["thumbnail_url"])
    await interaction.response.send_message(embed=embed, ephemeral=True)


client.run(cfg["bot_token"])
