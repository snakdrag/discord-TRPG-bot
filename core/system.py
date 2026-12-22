# core.system.py
from os.path import join as _join
from os.path import exists as _exists
from os.path import dirname as _dirname
from os.path import abspath as _abspath
from os import listdir as _listdir


def get_folder_path(folder: str, file: str):
    return _join(_dirname(_abspath(file)), folder.replace(".", "/"))


async def load_folder(folder: str, folder_path: str, load_function):
    if _exists(folder_path):
        success, fail = [], []
        for file_name in _listdir(folder_path):
            if file_name.endswith(".py") and not file_name.startswith("__"):
                extension = file_name[:-3]
                try:
                    await load_function(f"{folder}.{extension}")
                    success.append(extension)
                except Exception as e:
                    fail.append(f"{extension}:{e}")
        msg = f"成功載入:\n{"\n".join(success)}"
        if fail:
            msg += f"\n載入失敗:\n{"\n".join(fail)}"
    else:
        msg = f"未找到檔案:{folder_path}"
    return msg
