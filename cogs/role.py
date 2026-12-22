# cogs.role.py
import discord
from discord.ext import commands
from discord import app_commands
from core import *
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
        roles = await step.find(feature="role", query={"user_id": step.user_id})
        if name in [r["name"] for r in roles]:
            return await step.send(f"名稱「{name}」已存在")
        if call in [r["call"] for r in roles]:
            return await step.send(f"呼叫方式「{call}」已存在")
        url = str(interaction.user.display_avatar.url)
        if image is not None:
            url = image.url
        elif image_url is not None:
            url = image_url
        await step.insert_one(
            feature="role",
            document={
                "name": name,
                "call": call,
                "url": url,
                "user_id": step.user_id,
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
        role = await step.find_one(
            feature="role", query={"name": target, "user_id": step.user_id}
        )
        role_id = role["id"]
        roles = await step.find("role", {"user_id": step.user_id})
        if name in [r["name"] for r in roles if r["id"] != role_id]:
            return await step.send(f"名稱「{name}」已存在")
        if call in [r["call"] for r in roles if r["id"] != role_id]:
            return await step.send(f"呼叫方式「{call}」已存在")
        url = role["url"]
        if image is not None:
            url = image.url
        elif image_url is not None:
            url = image_url
        await step.update_one(
            feature="role",
            query={},
            update={
                "$set": {
                    "name": name,
                    "call": call,
                    "url": url,
                    "user_id": step.user_id,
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
        await step.delete_one(
            feature="role", query={"name": target, "user_id": step.user_id}
        )
        return await step.send(f"{target}刪除成功")


async def setup(bot: Bot):
    await bot.add_cogs(ROLE_MAIN)
