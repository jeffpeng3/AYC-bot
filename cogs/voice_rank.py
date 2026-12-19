import logging
from asyncio import create_task
from discord import (
    AllowedMentions,
    Bot,
    Member,
    VoiceState,
)
from discord.abc import Messageable
from discord.ext.commands import Cog

ENTRY_CHANNEL_ID = 1153635272840458270
logger = logging.getLogger(__name__)


class voice_rank:
    def __init__(self, bot: Bot):
        super().__init__(bot, "VOICE_WEBHOOK")

    @Cog.listener("on_voice_state_update")
    async def on_voice_state_update(
        self, member: Member, before: VoiceState, after: VoiceState
    ):
        if after.channel and after.channel.id == ENTRY_CHANNEL_ID:
            return
        if before.channel and before.channel.id != ENTRY_CHANNEL_ID:
            return
        base = member.guild.member_count
        if base == 0:
            logger.warning("這人數他媽的怎麼能為零阿")
            return
        current = len(after.channel.members)
        percentage = 1 - (current / base)
        percentage = min(percentage, 0.999)
        if not isinstance(after.channel, Messageable):
            logger.warning("這她媽為什麼不能傳訊息==")
        after.channel.send(
            f"恭喜 {member.mention} 領先全服 {percentage:.1f} 的人搶先加入語音",
            silent=True,
        )


def setup(bot: Bot):
    bot.add_cog(voice_rank(bot))
