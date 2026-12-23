import discord, os, aiohttp
from pathlib import Path
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

class Leaderboards(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.session: aiohttp.ClientSession | None = None

    async def cog_load(self) -> None:
        self.session = aiohttp.ClientSession()

    async def cog_unload(self) -> None:
        if self.session:
            await self.session.close()

    # Leaderboard Commands
    

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Leaderboards(bot))