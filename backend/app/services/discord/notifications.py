import logging

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def send_discord_message(content: str | None = None, embed: dict | None = None) -> bool:
    if not settings.DISCORD_BOT_TOKEN or not settings.DISCORD_CHANNEL_ID:
        return False
    url = f"https://discord.com/api/v10/channels/{settings.DISCORD_CHANNEL_ID}/messages"
    payload: dict = {}
    if content:
        payload["content"] = content
    if embed:
        payload["embeds"] = [embed]
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                url,
                json=payload,
                headers={"Authorization": f"Bot {settings.DISCORD_BOT_TOKEN}"},
            )
            if r.status_code >= 400:
                logger.warning("Discord API error: %s %s", r.status_code, r.text)
                return False
            return True
    except Exception:
        logger.exception("Discord send failed")
        return False


async def alert_new_lead(lead: dict, draft_reply: str | None = None) -> None:
    embed = {
        "title": "New lead" + (" 🔥" if lead.get("is_hot") else ""),
        "color": 0x087F8C,
        "fields": [
            {"name": "Name", "value": lead.get("name", "—"), "inline": True},
            {"name": "Email", "value": lead.get("email", "—"), "inline": True},
            {"name": "Persona", "value": lead.get("persona") or "unknown", "inline": True},
            {
                "name": "Message",
                "value": (lead.get("message") or "—")[:500],
                "inline": False,
            },
        ],
    }
    if draft_reply:
        embed["fields"].append(
            {"name": "Suggested reply", "value": draft_reply[:500], "inline": False}
        )
    await send_discord_message(embed=embed)


async def alert_budget_warning(percent: float, spend: float, budget: float) -> None:
    await send_discord_message(
        embed={
            "title": "AI budget warning",
            "description": f"Spend ${spend:.2f} of ${budget:.2f} ({percent:.0f}%)",
            "color": 0xFFA500,
        }
    )


async def alert_demo_unhealthy(project_name: str, demo_url: str) -> None:
    await send_discord_message(
        embed={
            "title": "Demo unhealthy",
            "description": f"**{project_name}** — {demo_url}",
            "color": 0xFF0000,
        }
    )
