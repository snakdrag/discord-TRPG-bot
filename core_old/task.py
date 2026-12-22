# core.task.py
from . import constant as _const
from .model import *
import datetime as _datetime


class Task(Engine):
    def __init__(self, bot: Bot):
        super().__init__(bot)
        # self.minutes_loop.start()

    @tasks.loop(minutes=1)
    async def minutes_loop(self): ...
