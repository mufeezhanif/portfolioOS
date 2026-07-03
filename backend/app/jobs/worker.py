"""APScheduler worker + Discord bot entrypoint."""

import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings
from app.core.database import async_session_factory
from app.services.writing import refresh_writing_cache

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")
settings = get_settings()


async def refresh_medium_feed():
    async with async_session_factory() as db:
        from app.models import SiteSettings

        row = await db.get(SiteSettings, 1)
        username = (row.settings.get("medium_username", "") if row else "") or ""
        if username:
            await refresh_writing_cache(db, username)
            await db.commit()
            logger.info("Medium feed refreshed for @%s", username)


async def check_demo_health():
    import httpx
    from sqlalchemy import select

    from app.models import Project
    from app.services.discord.notifications import alert_demo_unhealthy

    async with async_session_factory() as db:
        projects = (await db.execute(select(Project).where(Project.demo_url.isnot(None)))).scalars().all()
        async with httpx.AsyncClient(timeout=10) as client:
            for p in projects:
                was_healthy = p.demo_healthy
                healthy = True
                try:
                    r = await client.get(p.demo_url)
                    healthy = r.status_code < 400
                except Exception:
                    healthy = False
                p.demo_healthy = healthy
                if was_healthy and not healthy:
                    await alert_demo_unhealthy(p.name, p.demo_url or "")
        await db.commit()
        logger.info("Demo health check complete (%d projects)", len(projects))


async def run_daily_digest():
    from app.services.discord.digest import post_daily_digest

    async with async_session_factory() as db:
        await post_daily_digest(db)
        await db.commit()
    logger.info("Daily digest posted")


async def run_gap_miner_job():
    from app.services.ops.gap_miner import run_gap_miner

    async with async_session_factory() as db:
        created = await run_gap_miner(db)
        await db.commit()
        logger.info("Gap miner created/updated %d clusters", created)


async def check_budget_warning():
    from app.services.discord.notifications import alert_budget_warning
    from app.services.ops.budget import get_budget_status

    async with async_session_factory() as db:
        status = await get_budget_status(db)
        if status.level in ("warning", "degraded"):
            await alert_budget_warning(status.percent_used, status.monthly_spend_usd, status.budget_usd)


def _start_discord_bot():
    if not settings.DISCORD_BOT_TOKEN:
        logger.info("Discord bot token not set — skipping bot")
        return

    try:
        from app.jobs.discord_bot import run_bot

        asyncio.create_task(run_bot())
        logger.info("Discord bot task started")
    except Exception:
        logger.exception("Failed to start Discord bot")


def main():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    scheduler = AsyncIOScheduler()
    scheduler.add_job(lambda: asyncio.create_task(refresh_medium_feed()), "interval", hours=1)
    scheduler.add_job(lambda: asyncio.create_task(check_demo_health()), "cron", hour=3)
    scheduler.add_job(lambda: asyncio.create_task(run_daily_digest()), "cron", hour=settings.DISCORD_DIGEST_HOUR)
    scheduler.add_job(lambda: asyncio.create_task(run_gap_miner_job()), "cron", day_of_week="sun", hour=4)
    scheduler.add_job(lambda: asyncio.create_task(check_budget_warning()), "interval", hours=6)

    async def _serve() -> None:
        scheduler.start()
        _start_discord_bot()
        logger.info("Worker started — scheduler running")
        await asyncio.Event().wait()

    try:
        loop.run_until_complete(_serve())
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()


if __name__ == "__main__":
    main()
