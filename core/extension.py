# core.extension.py
from .autocomplete import Autocomplete
from .bot import Bot


class Cog_Extension(Autocomplete):
    def __init__(self, bot: Bot):
        super().__init__(bot)
