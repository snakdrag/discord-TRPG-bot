# cogs.role_cmd.py
from core import Cog_Extension, Bot
import discord
from discord.ext import commands
from discord import app_commands
from core.commands import Interaction, Message, EditMessageModal

MESSAGE = "message"
ROLE = "role"
ID = "id"
NAME = "name"
CALL = "call"
URL = "url"
USER_ID = "user_id"
GUILD_ID = "guild_id"


class ROLE_CMD(Cog_Extension):

    def __init__(self, bot: Bot):
        super().__init__(bot)
        bot.add_commands(
            app_commands.ContextMenu(
                name=f"查詢使用者名稱",
                callback=self._find_role_user,
            ),
            app_commands.ContextMenu(
                name=f"編輯角色訊息",
                callback=self._edit_role_message,
            ),
            app_commands.ContextMenu(
                name=f"刪除角色訊息",
                callback=self._delete_role_message,
            ),
        )

    async def _find_role_user(
        self, interaction: discord.Interaction, message: discord.Message
    ):
        step = Interaction(interaction)
        await step.first_step(ephemeral=True)
        if not message.webhook_id:
            return await step.send("並非webhook發言訊息")
        message_data = await self.db.find_one(feature=MESSAGE, query={}, id=message.id)
        if not message_data:
            return await step.send("查無資料")
        user_id = message_data[USER_ID]
        user = await self.bot.get_target_user(user_id=user_id)
        if user:
            return await step.send(f"{user.mention}\n{user.name}")
        else:
            return await step.send(f"查無使用者資料，使用者ID：{user_id}")

    async def _edit_role_message(
        self, interaction: discord.Interaction, message: discord.Message
    ):
        step = Interaction(interaction)
        step._send_function = interaction.response.send_message
        step.ephemeral = True
        if not message.webhook_id:
            return await step.send("並非webhook發言訊息")
        message_data = await self.db.find_one(feature=MESSAGE, query={}, id=message.id)
        if not message_data:
            return await step.send("查無資料")
        if interaction.user.id != message_data[USER_ID]:
            return await step.send("你不是使用者")
        return await interaction.response.send_modal(EditMessageModal(Message(message)))

    async def _delete_role_message(
        self, interaction: discord.Interaction, message: discord.Message
    ):
        step = Interaction(interaction)
        await step.first_step(ephemeral=True)
        if not message.webhook_id:
            return await step.send("並非webhook發言訊息")
        message_data = await self.db.find_one(feature=MESSAGE, query={}, id=message.id)
        if not message_data:
            return await step.send("查無資料")
        if interaction.user.id != message_data[USER_ID]:
            return await step.send("你不是使用者")
        try:
            await message.delete()
            await self.db.delete_one(feature=MESSAGE, query={}, id=message.id)
            return await step.send("訊息刪除成功")
        except discord.NotFound:
            await self.db.delete_one(feature=MESSAGE, query={}, id=message.id)
            return await step.send("查無資料")
        except discord.Forbidden:
            try:
                await Message(self, message).webhook_delete()
            except discord.Forbidden:
                return await step.send("機器人權限不足")
            except Exception as e:
                raise e


async def setup(bot: Bot):
    await bot.add_cogs(ROLE_CMD)
