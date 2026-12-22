import requests, discord, os
from pathlib import Path
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

class Leaderboards(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Guild leaderboards command
    @app_commands.command(
        name="leaderboards",
        description="View the guild leaderboards."
    )
    async def leaderboards(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message("Leaderboard")

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Leaderboards(bot))