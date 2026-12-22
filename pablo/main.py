import os, requests
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# Load environment variables from .env file and validate the presence of required variables
load_dotenv(Path(__file__).with_name(".env"))

guild_id_value = os.getenv("DISCORD_GUILD_ID")
if not guild_id_value:
    raise SystemExit("Missing DISCORD_GUILD_ID. Set it in pablo/.env.")
try:
    guild_id = int(guild_id_value)
except ValueError as error:
    raise SystemExit("DISCORD_GUILD_ID must be a numeric server ID.") from error
if guild_id <= 0:
    raise SystemExit("DISCORD_GUILD_ID must be a positive server ID.")
test_guild = discord.Object(id=guild_id)

# Ping command for testing purposes
@app_commands.command(
    name="ping-p",
    description="Check whether Pablo is responsive.",
)
async def ping_p(interaction: discord.Interaction) -> None:
    await interaction.response.send_message("Pong!")

# Load commands and sync them to the specified guild. Remove any global commands that match the names of the guild commands to make sure the guild commands are always matched with defined commands.
class PabloBot(commands.Bot):
    # Initialize
    def __init__(self) -> None:
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=discord.Intents.default(),
        )
        self.tree.add_command(ping_p)

    # Load cogs and sync commands to the specified guild and remove any matching global commands
    async def setup_hook(self) -> None:
        # Load cogs
        cogs_directory = Path(__file__).with_name("cogs")
        for cog_file in cogs_directory.glob("*.py"):
            if cog_file.name.startswith("_"):
                continue
            cog_name = f"cogs.{cog_file.stem}"
            try:
                await self.load_extension(cog_name)
                print(f"Loaded cog: {cog_name}")
            except Exception as error:
                print(f"Failed to load {cog_name}: {error}")

        # Sync commands
        self.tree.copy_global_to(guild=test_guild)
        command_names = {command.name for command in self.tree.get_commands()}
        global_commands = await self.tree.fetch_commands()
        removed_global_commands = 0
        for command in global_commands:
            if command.name in command_names:
                await command.delete()
                removed_global_commands += 1
        if removed_global_commands:
            print(f"Removed {removed_global_commands} matching global command(s).")
        synced = await self.tree.sync(guild=test_guild)
        print(f"Synced {len(synced)} commands to guild {test_guild.id}.")

    # Ready the bot
    async def on_ready(self) -> None:
        print(f"Pablo is online as {self.user}.")

# Define token and run the bot
token = os.getenv("DISCORD_TOKEN")
if not token:
    raise SystemExit("Missing DISCORD_TOKEN. Set it in pablo/.env.")

PabloBot().run(token)