# cogs.role.py
import discord
from discord import app_commands
from core.constant import *
from core import Cog_Extension, Bot
from core.commands import Interaction


class ROLE_MAIN(Cog_Extension):

    _group = app_commands.Group(name="角色", description="角色相關指令")

    @_group.command(name="新增", description="新增角色")
    async def _add(
        self,
        interaction: discord.Interaction,
        name: str,
        call: str,
        image: discord.Attachment = None,
        image_url: str = None,
    ):
        step = Interaction(interaction)
        await step.first_step()
        roles = await self.db.find(feature=ROLE, query={USER_ID: step.user_id})
        if name in [r[NAME] for r in roles]:
            return await step.send(f"名稱「{name}」已存在")
        if call in [r[CALL] for r in roles]:
            return await step.send(f"呼叫方式「{call}」已存在")
        url = str(interaction.user.display_avatar.url)
        if image is not None:
            url = image.url
        elif image_url is not None:
            url = image_url
        await self.db.insert_one(
            feature=ROLE,
            document={
                NAME: name,
                CALL: call,
                URL: url,
                USER_ID: step.user_id,
            },
        )
        return await step.send(f"成功新增角色{name}，呼叫方式：{call}")

    @_group.command(name="編輯", description="編輯角色")
    async def _change(
        self,
        interaction: discord.Interaction,
        target: str,
        name: str = None,
        call: str = None,
        image: discord.Attachment = None,
        image_url: str = None,
    ):
        step = Interaction(interaction)
        await step.first_step()
        role = await self.db.find_one(
            feature=ROLE, query={NAME: target, USER_ID: step.user_id}
        )
        if not role:
            return await step.send("查無目標角色")
        role_id = role[ID]
        roles = await self.db.find(feature=ROLE, query={USER_ID: step.user_id})
        if name in [r[NAME] for r in roles if r[ID] != role_id]:
            return await step.send(f"名稱「{name}」已存在")
        if call in [r[CALL] for r in roles if r[ID] != role_id]:
            return await step.send(f"呼叫方式「{call}」已存在")
        url = role[URL]
        if image is not None:
            url = image.url
        elif image_url is not None:
            url = image_url
        await self.db.update_one(
            feature=ROLE,
            query={},
            update={
                "$set": {
                    NAME: name or target,
                    CALL: call or role[call],
                    URL: url,
                }
            },
            id=role_id,
        )
        return await step.send(f"成功編輯角色{name}，呼叫方式：{call}")

    @_group.command(name="刪除", description="刪除角色")
    async def _delete(
        self,
        interaction: discord.Interaction,
        target: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        await self.db.delete_one(
            feature=ROLE, query={NAME: target, USER_ID: step.user_id}
        )
        for player in await self.db.find(
            feature=PLAYER,
            query={NAME: target, USER_ID: step.user_id},
        ):
            player_id = str(player[ID])
            await self.db.update_many(
                feature=ATTRIBUTE,
                query={GUILD_ID: player[GUILD_ID]},
                update={"$unset": {f"{PLAYER}.{player_id}": ""}},
            )
        await self.db.delete_many(
            feature=PLAYER, query={NAME: target, USER_ID: step.user_id}
        )
        return await step.send(f"{target}刪除成功")


async def setup(bot: Bot):
    await bot.add_cogs(ROLE_MAIN)
