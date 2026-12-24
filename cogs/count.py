# cogs.count.py
import discord
from discord import app_commands
from core.constant import *
from core import Cog_Extension, Bot, Count_result


class COUNT_MAIN(Cog_Extension):

    _group = app_commands.Group(name="計算", description="計算相關指令")

    @_group.command(name="計算機", description="計算輸入")
    @app_commands.describe(text="算式")
    async def _calculator(
        self,
        interaction: discord.Interaction,
        text: str,
    ):
        return await interaction.response.send_message(
            f"{interaction.user.mention}\n{text.strip()} → {Count_result.evaluate(text)}"
        )

    @_group.command(name="擲骰", description="選擇coc或dnd模式")
    @app_commands.describe(
        mode="模式",
        value="數值",
        description="附加描述",
        time="擲骰次數",
    )
    async def _dice(
        self,
        interaction: discord.Interaction,
        mode: str,
        value: str,
        description: str = None,
        time: int = 1,
    ):
        time = min(max(time, 1), 100)
        dnd_result = ()
        try:
            dnd_result = Count_result.dnd_result(value)
        except:
            return await interaction.response.send_message("並非允許的計算")
        if mode.startswith(Count_result.coc7e[:3]):
            value = dnd_result[1]
            version = 6 if mode == Count_result.coc6e else 7
            output = f"\n1D100 ≦ {value}：\n{"\n".join([
                f"{i+1}. {Count_result.coc_result(value,version=version)[0]}"for i in range(time)])
                if time>1 else f"{Count_result.coc_result(value,version=version)[0]}"}"
        elif mode == Count_result.dnd:
            output = f"\n{value}：\n{"\n".join([
            f"{i+1}. {dnd_result[0]}"for i in range(time)])
            if time>1 else f"{dnd_result[0]}"}"
        return await interaction.response.send_message(
            f"{interaction.user.mention} {description.strip()if description else""}{output}"
        )

    @_group.command(
        name="切割", description="將數字分割成指定數量，數值總何為初始數字，最小為零"
    )
    @app_commands.describe(
        num="被切割數字",
        count="切割數量",
    )
    async def _cuts(
        self,
        interaction: discord.Interaction,
        num: int,
        count: int,
    ):
        return await interaction.response.send_message(
            f"{interaction.user.mention}\n{num} → {"+".join(map(str,Count_result.cut_result(num,count)))}"
        )

    @_group.command(
        name="隨機",
        description=f"在兩數之間隨機取數",
    )
    @app_commands.describe(mode="整數或浮點數", num_a="num_a", num_b="num_b")
    async def _random(
        self,
        interaction: discord.Interaction,
        mode: str,
        num_a: float,
        num_b: float,
    ):
        result = Count_result.rand_result(num_a, num_b)
        if mode == INT:
            a, b, result = int(a), int(b), int(result)
        return await interaction.response.send_message(
            f"{interaction.user.mention}\n{a}～{b} → {result}"
        )

    @_random.autocomplete("mode")
    async def _rand_autocomplete_mode(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        return [
            app_commands.Choice(name="整數", value=INT),
            app_commands.Choice(name="浮點數", value=FLOAT),
        ]


async def setup(bot: Bot):
    await bot.add_cogs(COUNT_MAIN)
