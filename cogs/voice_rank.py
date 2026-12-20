import logging
from time import monotonic

from discord import (
    AllowedMentions,
    Bot,
    Member,
    VoiceState,
)
from discord.abc import Messageable
from discord.ext.commands import Cog

ENTRY_CHANNEL_ID = 1153635272840458270
COOLDOWN_SECONDS = 300
MAX_PERCENTAGE = 99.9
logger = logging.getLogger(__name__)


class voice_rank(Cog):
    def __init__(self) -> None:
        self._announced_at: dict[int, float] = {}

    def _should_announce(self, member_id: int, now: float) -> bool:
        last = self._announced_at.get(member_id)
        return last is None or now - last >= COOLDOWN_SECONDS

    def _mark_announced(self, member_id: int, now: float) -> None:
        self._announced_at = {
            mid: ts
            for mid, ts in self._announced_at.items()
            if now - ts < COOLDOWN_SECONDS
        }
        self._announced_at[member_id] = now

    @Cog.listener("on_voice_state_update")
    async def on_voice_state_update(
        self, member: Member, before: VoiceState, after: VoiceState
    ):
        channel = after.channel
        if channel is None or channel.id == ENTRY_CHANNEL_ID:
            return
        if before.channel is not None and before.channel.id != ENTRY_CHANNEL_ID:
            return

        now = monotonic()
        if not self._should_announce(member.id, now):
            return
        if not isinstance(channel, Messageable):
            logger.warning("頻道 %s 不能傳訊息", channel.id)
            return

        base = (member.guild.member_count or 0) - 1
        if base <= 0:
            logger.warning("伺服器 %s 人數為 %s，略過", member.guild.id, base + 1)
            return

        current = len(channel.members) - 1
        percentage = min(100 * (1 - current / base), MAX_PERCENTAGE)

        await channel.send(
            f"恭喜 {member.mention} 領先全服 {percentage:.1f}% 的人搶先加入 {channel.mention}",
            silent=True,
            allowed_mentions=AllowedMentions.none(),
        )
        self._mark_announced(member.id, now)


def setup(bot: Bot):
    bot.add_cog(voice_rank())
