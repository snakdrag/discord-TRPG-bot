# core.autocomplete.py
from .check import Check
from .bot import Bot


class Autocomplete(Check):
    def __init__(self, bot: Bot):
        super().__init__(bot)
