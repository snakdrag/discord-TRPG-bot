# main.py
import discord
from discord.ext import commands
from core import Bot
from core.system import load_folder, get_folder_path
from dotenv import load_dotenv
from os import getenv

folder = "cogs"
folder_path = get_folder_path(folder=folder, file=__file__)
load_dotenv(f"{folder_path[:-4]}.bot.env")

intents = discord.Intents.default()

intents.message_content = True
intents.webhooks = True
intents.members = True
intents.guilds = True

bot = Bot(
    command_prefix="|",
    intents=intents,
    folder=folder,
    folder_path=folder_path,
    url=getenv("MONGO_URI"),
)


@bot.command(name="restart")
@commands.is_owner()
async def _restart(ctx: commands.Context, sync: bool = False):
    msg = await ctx.send(await load_folder(folder, folder_path, bot.load))
    if sync:
        msg += f"\nSynced {len(await bot.tree.sync())} commands."
    return await ctx.send(msg)


@bot.command(name="load")
@commands.is_owner()
async def _load(ctx: commands.Context, *extensions: str):
    for extension in extensions:
        try:
            await bot.load(f"{folder}.{extension}")
            await ctx.send(f"Loaded **{extension}** 成功")
        except commands.ExtensionNotFound:
            await ctx.send(f"**{extension}**未找到")
        except Exception as e:
            await ctx.send(f"Load **{extension}** 失敗: ```{e}```")


@bot.command(name="unload")
@commands.is_owner()
async def _unload(ctx: commands.Context, *extensions: str):
    for extension in extensions:
        try:
            await bot.unload_extension(f"{folder}.{extension}")
            await ctx.send(f"Unloaded **{extension}** 成功")
        except commands.ExtensionNotFound:
            await ctx.send(f"**{extension}**未找到")
        except Exception as e:
            await ctx.send(f"Unload **{extension}** 失敗: ```{e}```")


@bot.event
async def on_ready():
    print(">>Bot is online<<")
    if not await bot.db.ping():
        print("Failed to connect MongoDB")


def main():
    try:
        bot.run(getenv("TOKEN"))
    except Exception as e:
        print(e)
    finally:
        bot.db.close()


if __name__ == "__main__":
    main()
