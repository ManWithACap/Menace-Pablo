import os
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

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


@app_commands.command(
    name="ping-p",
    description="Check whether Pablo is responsive.",
)
async def ping_p(interaction: discord.Interaction) -> None:
    await interaction.response.send_message("Pong!")


class PabloBot(commands.Bot):
    def __init__(self) -> None:
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=discord.Intents.default(),
        )
        self.tree.add_command(ping_p)

    async def setup_hook(self) -> None:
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

    async def on_ready(self) -> None:
        print(f"Pablo is online as {self.user}.")


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise SystemExit("Missing DISCORD_TOKEN. Set it in pablo/.env.")

PabloBot().run(token)