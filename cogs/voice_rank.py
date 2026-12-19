import logging
from time import time

from discord import (
    AllowedMentions,
    Bot,
    Member,
    VoiceState,
)
from discord.abc import Messageable
from discord.ext.commands import Cog

ENTRY_CHANNEL_ID = 1153635272840458270
DEDUPLICATE_WINDOW = 1800
logger = logging.getLogger(__name__)


class voice_rank(Cog):
    def __init__(self) -> None:
        self.deduplicate: dict[int, float] = {}

    @Cog.listener("on_voice_state_update")
    async def on_voice_state_update(
        self, member: Member, before: VoiceState, after: VoiceState
    ):
        try:
            if after.channel and after.channel.id == ENTRY_CHANNEL_ID:
                return
            if before.channel and before.channel.id != ENTRY_CHANNEL_ID:
                return
            if (
                member.id in self.deduplicate
                and time() - self.deduplicate[member.id] < DEDUPLICATE_WINDOW
            ):
                return
            base = member.guild.member_count - 1
            if base <= 0:
                logger.warning("這人數他媽的怎麼能為零阿")
                return
            current = len(after.channel.members) - 1
            percentage = 1 - (current / base)
            percentage = min(percentage, 0.999)
            if not isinstance(after.channel, Messageable):
                logger.warning("這她媽為什麼不能傳訊息==")
            await after.channel.send(
                f"恭喜 {member.mention} 領先全服 {100 * percentage:.1f}% 的人搶先加入 {after.channel.mention}",
                silent=True,
                allowed_mentions=AllowedMentions.none(),
            )
        finally:
            now = time()
            self.deduplicate = {
                k: v for k, v in self.deduplicate.items() if now - v < DEDUPLICATE_WINDOW
            }
            self.deduplicate[member.id] = now


def setup(bot: Bot):
    bot.add_cog(voice_rank())
