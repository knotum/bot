from knotum_bot.core.bot import KnotumBot

from .teachers import Teachers


async def setup(bot: KnotumBot) -> None:
    await bot.add_cog(Teachers(bot))
