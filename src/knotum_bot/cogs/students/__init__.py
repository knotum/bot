from knotum_bot.core.bot import KnotumBot

from .students import Students


async def setup(bot: KnotumBot) -> None:
    await bot.add_cog(Students(bot))
