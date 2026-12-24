# cogs.count_msg.py
import discord
from discord.ext import commands
from core.constant import *
from core import Cog_Extension, Bot, Count_result


class COUNT_MSG(Cog_Extension):

    async def _message(self, message: discord.Message):
        parts = message.content.split(maxsplit=4)
        if len(parts) > 0:
            command = parts[0].lower()
        else:
            return
        if command == r"\ca":
            if len(parts) < 2:
                return await message.channel.send(
                    f"{message.author.mention} : {command} <計算輸入>"
                )
            text = parts[1]
            return await message.channel.send(
                f"{message.author.mention}\n{text.strip()} → "
                f"{Count_result.evaluate(text)}"
            )
        if command.startswith("\coc"):
            if len(parts) < 2:
                return await message.channel.send(
                    f"{message.author.mention} : "
                    f"{command} <比對值> <描述（可選）> <擲骰次數（可選）>"
                )
            try:
                value = int(parts[1])
                text = parts[2] if len(parts) > 2 else None
                time = int(parts[3]) if len(parts) > 3 else 1
            except ValueError:
                return await message.channel.send("比對數值需為數字")
            time = min(max(time, 1), 100)
            version = 6 if command[3:].startswith("6") else 7
            output = f"\n1D100 ≦ {value}：\n{"\n".join([
                f"{i+1}. {Count_result.coc_result(value,version=version)[0]}"for i in range(time)])
                if time>1 else f"{Count_result.coc_result(value,version=version)[0]}"}"
            return await message.channel.send(
                f"{message.author.mention} {text.strip()if text else""}{output}"
            )
        if command == "\dnd":
            if len(parts) < 2:
                return await message.channel.send(
                    f"{message.author.mention} : "
                    f"{command} <表達式> <描述（可選）> <擲骰次數（可選）>"
                )
            text = parts[2] if len(parts) > 2 else None
            try:
                time = int(parts[3]) if len(parts) > 3 else 1
            except ValueError:
                return await message.channel.send("次數需為整數")
            time = min(max(time, 1), 100)
            results = [Count_result.dnd_result(parts[1])[0] for _ in range(time)]
            if time > 1:
                output = f"{parts[1]}：\n{"\n".join(
                [f"{i+1}. {res}"for i,res in enumerate(results)])}"
            else:
                output = f"\n{parts[1]}：\n{results[0]}"
            return await message.channel.send(
                f"{message.author.mention} {text.strip()if text else""}{output}"
            )
        if command == r"\cut":
            if len(parts) < 3:
                return await message.channel.send(
                    f"{message.author.mention} : {command} <切割數值> <切割數量>"
                )
            try:
                sum_val, num = int(parts[1]), int(parts[2])
            except ValueError:
                return await message.channel.send("數值需為整數")
            if sum_val <= 0 or num <= 0:
                return await message.channel.send(f"數值必須 > 0")
            if num == 1:
                output = str(sum_val)
            else:
                output = "+".join(map(str, Count_result.cut_result(sum_val, num)))
            return await message.channel.send(
                f"{message.author.mention}\n{sum_val} → {output}"
            )
        if command == r"\int" or command == r"\float":
            if len(parts) < 3:
                return await message.channel.send(
                    f"{message.author.mention} : {command} <num a> <num b>"
                )
            try:
                num_a, num_b = float(parts[1]), float(parts[2])
            except ValueError:
                return await message.channel.send(f"需為數值")
            result = Count_result.rand_result(num_a, num_b)
            if command == r"\int":
                a, b, result = int(a), int(b), int(result)
            return await message.channel.send(
                f"{message.author.mention}\n{a}～{b} → {result}"
            )

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        return await self._message(message)


async def setup(bot: Bot):
    await bot.add_cogs(COUNT_MSG)
