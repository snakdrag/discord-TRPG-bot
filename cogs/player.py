# cogs.role.py
import discord
from discord import app_commands
from core.constant import *
from core import Cog_Extension, Bot, Count_result
from core.commands import Interaction


class PLAYER_MAIN(Cog_Extension):

    _group = app_commands.Group(name="玩家", description="玩家相關指令")

    @_group.command(name="新增", description="新增玩家")
    async def _add(
        self,
        interaction: discord.Interaction,
        target: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        role = await self.db.find_one(
            feature=ROLE, query={NAME: target, USER_ID: step.user_id}
        )
        if not role:
            return await step.send("查無目標角色")

        if await self.db.find_one(
            feature=PLAYER,
            query={NAME: target, USER_ID: step.user_id, GUILD_ID: step.guild_id},
        ):
            return await step.send(f"玩家{target}已存在")
        insert_result = await self.db.insert_one(
            feature=PLAYER,
            document={
                NAME: target,
                USER_ID: step.user_id,
                GUILD_ID: step.guild_id,
                ITEMS: [],
                ARMORS: [],
                SKILLS: [],
                STATES: [],
            },
        )
        player_id = str(insert_result.inserted_id)
        for attribute in await self.db.find(
            feature=ATTRIBUTE, query={GUILD_ID: step.guild_id}
        ):
            default_val = Count_result.dnd_result(attribute.get(DEFAULT, 0))[1]
            await self.db.update_one(
                feature=ATTRIBUTE,
                query={},
                update={
                    "$set": {
                        f"{PLAYER}.{player_id}": {
                            MAX: default_val,
                            NOW: default_val,
                            BASIC: default_val,
                        }
                    }
                },
                id=attribute[ID],
            )
        return await step.send(f"成功新增玩家{target}")

    @_group.command(name="刪除", description="刪除玩家")
    async def _delete(
        self,
        interaction: discord.Interaction,
        target: str,
    ):
        step = Interaction(interaction)
        await step.first_step()
        player = await self.db.find_one(
            feature=PLAYER,
            query={NAME: target, USER_ID: step.user_id, GUILD_ID: step.guild_id},
        )
        if not player:
            return await step.send(f"查無玩家 {target}")
        player_id = str(player[ID])
        await self.db.delete_one(
            feature=PLAYER, query={NAME: target, USER_ID: step.user_id}
        )
        await self.db.update_many(
            feature=ATTRIBUTE,
            query={GUILD_ID: step.guild_id},
            update={"$unset": {f"{PLAYER}.{player_id}": ""}},
        )
        return await step.send(f"{target}刪除成功")


async def setup(bot: Bot):
    await bot.add_cogs(PLAYER_MAIN)
