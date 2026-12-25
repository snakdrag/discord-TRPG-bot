# cogs.card.py
import discord
from discord import app_commands
from core.constant import *
from core import Cog_Extension, Bot, Count_result
from core.commands import Interaction


class CARD_MAIN(Cog_Extension):

    _group = app_commands.Group(name="卡片", description="卡片相關指令")

    @_group.command(name="設定", description="卡片設定")
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        rules="規則",
    )
    async def _set(
        self,
        interaction: discord.Interaction,
        rules: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        await self.db.update_one(
            feature=CARD,
            query={},
            update={"$set": {RULES: rules, ID: step.guild_id}},
            upsert=True,
            id=step.guild_id,
        )
        return await step.send(f"規則:\n{rules}")

    @_group.command(
        name="屬性新增",
        description="新增屬性",
    )
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        name="屬性名稱",
        value="屬性預設數值（可為表達式）",
        description="屬性描述",
    )
    async def _attribute_add(
        self,
        interaction: discord.Interaction,
        name: str,
        value: str,
        description: str = None,
    ):
        step = Interaction(interaction)
        await step.first_step()
        Count_result.dnd_result(value)
        if await self.db.find_one(
            feature=ATTRIBUTE, query={NAME: name, GUILD_ID: step.guild_id}
        ):
            return await step.send(f"名為{name}的屬性已存在")
        await self.db.insert_one(
            feature=ATTRIBUTE,
            document={
                NAME: name,
                DEFAULT: value,
                DESCRIPTION: description,
                GUILD_ID: step.guild_id,
            },
        )
        return await step.send(f"{name}:{value} 新增成功\n描述：\n{description}")

    @_group.command(
        name="屬性編輯",
        description="編輯屬性（數值編輯不影響已存在角色卡之屬性）",
    )
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        target="目標屬性",
        name="新屬性名稱",
        value="新屬性數值",
        description="新屬性描述",
    )
    async def _attribute_change(
        self,
        interaction: discord.Interaction,
        target: str,
        name: str = None,
        value: str = None,
        description: str = None,
    ):
        step = Interaction(interaction)
        await step.first_step()
        Count_result.dnd_result(value)
        attribute = await self.db.find_one(
            feature=ATTRIBUTE, query={NAME: target, GUILD_ID: step.guild_id}
        )
        if not attribute:
            return await step.send("查無目標屬性")

        if await self.db.find_one(
            feature=ATTRIBUTE, query={NAME: name, GUILD_ID: step.guild_id}
        ):
            return await step.send(f"名為{name}的屬性已存在")
        await self.db.update_one(
            feature=ATTRIBUTE,
            query={NAME: target, GUILD_ID: step.guild_id},
            update={
                "$set": {
                    NAME: name or target,
                    DEFAULT: value or attribute[DEFAULT],
                    DESCRIPTION: description or attribute[DESCRIPTION],
                }
            },
        )
        return await step.send(f"{name or target}編輯成功")

    @_group.command(
        name="屬性刪除",
        description="刪除屬性",
    )
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.default_permissions(administrator=True)
    @app_commands.describe(
        target="目標屬性",
    )
    async def _attribute_delete(
        self,
        interaction: discord.Interaction,
        target: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        attribute = await self.db.find_one(
            feature=ATTRIBUTE, query={NAME: target, GUILD_ID: step.guild_id}
        )
        if not attribute:
            return await step.send("查無目標屬性")
        await self.db.delete_one(feature=ATTRIBUTE, query={}, id=attribute[ID])
        return await step.send(f"刪除成功")

    @_group.command(
        name="屬性展示",
        description="展示屬性",
    )
    async def _attribute_show(
        self,
        interaction: discord.Interaction,
        target: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        attribute = await self.db.find_one(
            feature=ATTRIBUTE, query={NAME: target, GUILD_ID: step.guild_id}
        )
        if not attribute:
            return await step.send("查無目標屬性")
        name = attribute.get(NAME, "未知")
        value = attribute.get(DEFAULT, "未知")
        description = attribute.get(DESCRIPTION, "未知")
        return await step.send(f"{name}:{value}\n描述：\n{description}")

    @_group.command(name="展示", description="展示卡片")
    @app_commands.describe(
        guild="伺服器",
    )
    async def _show(
        self,
        interaction: discord.Interaction,
        guild: str = None,
    ):
        step = Interaction(interaction)
        await step.first_step()
        guild_id = int(guild) if guild and guild.isdigit() else step.guild_id
        card = await self.db.find_one(feature=CARD, query={}, id=guild_id)
        return await step.send(
            f"# 伺服器：{step.bot.get_guild_name(guild_id)}\n規則{card.get(RULES)}"
        )


async def setup(bot: Bot):
    await bot.add_cogs(CARD_MAIN)
