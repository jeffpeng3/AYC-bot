from asyncio import create_task
from os import getenv

from aiohttp import ClientSession
from discord import Bot, Webhook
from discord.ext.commands import Cog

from core.shared import get_client


class WebhookLogger(Cog):
    def __init__(self, bot: Bot, env_key: str):
        url = getenv(env_key, "")
        if not url:
            raise RuntimeError(f"缺少環境變數 {env_key}")
        self.bot = bot
        self.env_key = env_key
        self.session: ClientSession | None = None
        self.webhook: Webhook | None = None
        create_task(self._init())

    async def _init(self) -> None:
        self.session = await get_client()
        self.webhook = Webhook.from_url(getenv(self.env_key), session=self.session)
