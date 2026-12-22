# core.commands.py
from .database import DataBase
from .bot import Bot
import discord
from discord.utils import MISSING
from typing import Any


class Addon:
    def __init__(
        self,
        db: DataBase,
        user_id: int = None,
        guild_id: int = None,
        send_function=None,
    ):
        self.db = db
        self.user_id = user_id
        self.guild_id = guild_id
        self._send_function = send_function

    async def send(
        self,
        content: str = MISSING,
        *,
        ephemeral: bool = MISSING,
        embed: discord.Embed = MISSING,
    ):
        if self._send_function:
            if embed is MISSING and content is MISSING:
                content = "無發送內容"
            return await self._send_function(
                content=content,
                ephemeral=ephemeral,
                embed=embed,
            )
        else:
            return

    async def find_one(
        self,
        feature: str,
        query: dict,
        *,
        id: Any = None,
    ):
        return await self.db.find_one(feature=feature, query=query, id=id)

    async def find(
        self,
        feature: str,
        query: dict,
    ):
        return await self.db.find(feature=feature, query=query)

    async def insert_one(
        self,
        feature: str,
        document: dict,
    ):
        return await self.db.insert_one(feature=feature, document=document)

    async def update_one(
        self,
        feature: str,
        query: dict,
        update: dict,
        upsert: bool = False,
        *,
        id: Any = None,
    ):
        return await self.db.update_one(
            feature=feature, query=query, update=update, upsert=upsert, id=id
        )

    async def update_many(
        self,
        feature: str,
        query: dict,
        update: dict,
        upsert: bool = False,
    ):
        return await self.db.update_many(
            feature=feature, query=query, update=update, upsert=upsert
        )

    async def delete_one(
        self,
        feature: str,
        query: dict,
        *,
        id: Any = None,
    ):
        return await self.db.delete_one(feature=feature, query=query, id=id)

    async def delete_many(
        self,
        feature: str,
        query: dict,
    ):
        return await self.db.delete_many(feature=feature, query=query)


class Message(Addon):
    def __init__(
        self,
        db: DataBase,
        message: discord.Message,
    ):
        self.message = message
        self.message_id = message.id
        self.thread, self.webhook_channel = (
            (message.channel, message.channel.parent)
            if isinstance(message.channel, discord.Thread) and message.channel.parent
            else (MISSING, message.channel)
        )
        self.webhook = None
        super().__init__(
            db=db,
            user_id=message.author.id,
            guild_id=message.guild.id if message.guild else None,
            send_function=message.channel.send,
        )

    def check_is_bot(self):
        return self.message.author.bot

    def check_in_guild(self):
        return self.message.guild

    async def webhook_get(self):
        me_id = self.message.guild.me.id
        webhooks: list[discord.Webhook] = await self.webhook_channel.webhooks()
        for webhook in webhooks:
            if webhook.user.id == me_id:
                return webhook
        self.webhook: discord.Webhook = await self.webhook_channel.create_webhook(
            name="RCHOOK"
        )
        return self.webhook

    async def webhook_send(self, content: str, call: str):
        role: dict = await self.find_one(
            feature="role", query={"call": call, "user_id": self.user_id}
        )
        if not role:
            return False
        self.webhook = self.webhook or await self.webhook_get()
        message: discord.WebhookMessage = await self.webhook.send(
            content=content,
            thread=self.thread,
            wait=True,
            username=role.get("name", "未知"),
            avatar_url=role.get("url", MISSING),
        )
        await self.message.delete()
        await self.update_one(
            feature="message",
            query={"id": message.id, "user_id": self.user_id},
            upsert=True,
        )
        return True

    async def webhook_edit(self, content: str):
        self.webhook = self.webhook or await self.webhook_get()
        await self.webhook.edit_message(
            thread=self.thread, message_id=self.message_id, content=content
        )

    async def webhook_delete(self):
        self.webhook = self.webhook or await self.webhook_get()
        await self.webhook.delete_message(self.message_id, thread=self.thread)
        await self.delete_one(feature="message", query={"id": self.message_id})


class Interaction(Addon):
    def __init__(self, interaction: discord.Interaction):
        self.interaction = interaction
        self.bot: Bot = interaction.client
        super().__init__(
            db=self.bot.db,
            user_id=interaction.user.id,
            guild_id=interaction.guild_id,
            send_function=interaction.followup.send,
        )

    async def first_step(self, *, ephemeral: bool = False, thinking: bool = False):
        self.ephemeral = ephemeral
        await self.interaction.response.defer(
            ephemeral=self.ephemeral, thinking=thinking
        )
        return self.guild_id, self.user_id
