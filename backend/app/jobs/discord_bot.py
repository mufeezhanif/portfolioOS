"""Discord slash commands — graceful no-op if token unset."""

import logging

import discord
from discord import app_commands

from app.core.config import get_settings
from app.core.database import async_session_factory

logger = logging.getLogger("discord_bot")
settings = get_settings()


class PortfolioBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        @self.tree.command(name="publish", description="Generate blog draft from a project case study")
        @app_commands.describe(project="Project name (partial match)")
        async def publish(interaction: discord.Interaction, project: str):
            await interaction.response.defer(thinking=True)
            from app.services.discord.digest import generate_blog_from_project

            async with async_session_factory() as db:
                link = await generate_blog_from_project(db, project)
                await db.commit()
            if link:
                await interaction.followup.send(f"Blog draft created. Review in admin: {link}")
            else:
                await interaction.followup.send("No published case study found for that project.")

        await self.tree.sync()


async def run_bot():
    if not settings.DISCORD_BOT_TOKEN:
        return
    client = PortfolioBot()
    try:
        await client.start(settings.DISCORD_BOT_TOKEN)
    except Exception:
        logger.exception("Discord bot crashed")
