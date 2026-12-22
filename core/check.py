# core.check.py
from . import constant as _const
from .engine import Engine
import discord
from discord import app_commands
from .bot import Bot


class Check(Engine):
    def __init__(self, bot: Bot):
        super().__init__(bot)

    @staticmethod
    def is_gm():
        async def predicate(interaction: discord.Interaction) -> bool:
            if interaction.user.guild_permissions.manage_guild:
                return True
            gm_role_id: int  # 管理員身份組
            if not gm_role_id:
                return False
            return any(role.id == gm_role_id for role in interaction.user.roles)

        return app_commands.check(predicate)
