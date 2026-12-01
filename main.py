

import os
import json
import discord
from discord import app_commands

WHITELIST_FILE = "whitelisted_servers.json"

OWNER_ID = 0  # REPLACE WITH YOUR DISCORD USER ID


def load_whitelist():
    if not os.path.exists(WHITELIST_FILE):
        return []

    try:
        with open(WHITELIST_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_whitelist():
    with open(WHITELIST_FILE, "w") as file:
        json.dump(whitelisted_servers, file, indent=4)


whitelisted_servers = load_whitelist()


class KyMarBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


bot = KyMarBot()


@bot.event
async def on_ready():
    print(f"Ky'Mar online as {bot.user}")


@bot.event
async def on_guild_join(guild):
    if str(guild.id) not in whitelisted_servers:
        await guild.leave()


@bot.tree.command(name="ping", description="Check bot response")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Ky'Mar is online!",
        ephemeral=True
    )


@bot.tree.command(name="whitelist", description="Manage approved servers")
@app_commands.describe(
    action="Choose an action",
    server_id="The Discord server ID"
)
@app_commands.choices(action=[
    app_commands.Choice(name="Add", value="add"),
    app_commands.Choice(name="Remove", value="remove"),
    app_commands.Choice(name="List", value="list")
])
async def whitelist(
    interaction: discord.Interaction,
    action: app_commands.Choice[str],
    server_id: str = None
):
    if interaction.user.id != OWNER_ID:
        return await interaction.response.send_message(
            "You are not authorized to manage the whitelist.",
            ephemeral=True
        )

    if action.value == "add":
        if not server_id or not server_id.isdigit():
            return await interaction.response.send_message(
                "Provide a valid server ID.",
                ephemeral=True
            )

        if server_id in whitelisted_servers:
            return await interaction.response.send_message(
                "That server is already whitelisted.",
                ephemeral=True
            )

        whitelisted_servers.append(server_id)
        save_whitelist()

        await interaction.response.send_message(
            f"Server `{server_id}` has been whitelisted.",
            ephemeral=True
        )

    elif action.value == "remove":
        if not server_id or not server_id.isdigit():
            return await interaction.response.send_message(
                "Provide a valid server ID.",
                ephemeral=True
            )

        if server_id not in whitelisted_servers:
            return await interaction.response.send_message(
                "That server is not whitelisted.",
                ephemeral=True
            )

        whitelisted_servers.remove(server_id)
        save_whitelist()

        await interaction.response.send_message(
            f"Server `{server_id}` has been removed from the whitelist.",
            ephemeral=True
        )

    elif action.value == "list":
        if not whitelisted_servers:
            return await interaction.response.send_message(
                "No servers are currently whitelisted.",
                ephemeral=True
            )

        server_list = "\n".join(
            f"`{server_id}`" for server_id in whitelisted_servers
        )

        await interaction.response.send_message(
            f"**Ky'Mar Whitelisted Servers**\n{server_list}",
            ephemeral=True
        )


token = os.getenv("DISCORD_TOKEN")

if not token:
    raise RuntimeError("Missing DISCORD_TOKEN environment variable")

if OWNER_ID == 0:
    raise RuntimeError("Set OWNER_ID to your Discord user ID")

bot.run(token)
