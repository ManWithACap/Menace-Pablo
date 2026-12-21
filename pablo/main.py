import os
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))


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
        await self.tree.sync()

    async def on_ready(self) -> None:
        print(f"Pablo is online as {self.user}.")


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise SystemExit("Missing DISCORD_TOKEN. Set it in pablo/.env.")

PabloBot().run(token)