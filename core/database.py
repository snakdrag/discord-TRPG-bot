# core.database.py
from .constant import *
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
from typing import Any


class DataBase:
    def __init__(self, url: str):
        try:
            self.client = AsyncIOMotorClient(host=url)
            self.db = self.client["RCTRPG"]
            self.card: AsyncIOMotorCollection = self.db.card
            self.role: AsyncIOMotorCollection = self.db.role
            self.player: AsyncIOMotorCollection = self.db.player
            self.message: AsyncIOMotorCollection = self.db.message
            self.attribute: AsyncIOMotorCollection = self.db.attribute
            self._registry: dict[str, AsyncIOMotorCollection] = {
                CARD: self.card,
                ROLE: self.role,
                PLAYER: self.player,
                MESSAGE: self.message,
                ATTRIBUTE: self.attribute,
            }
        except Exception as e:
            print(f"資料庫加載失敗:{e}")

    def close(self):
        if self.client:
            self.client.close()
            print(f"資料庫關閉")

    async def ping(self):
        if not self.client:
            return False
        try:
            await self.client.admin.command(command="ping")
            return True
        except Exception as e:
            print(e)
            return False

    async def find_one(
        self,
        feature: str,
        query: dict,
        *,
        id: Any = None,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        if id is not None:
            return await collection.find_one({ID: id})
        return await collection.find_one(query)

    async def find(
        self,
        feature: str,
        query: dict,
        *,
        length: int = None,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        return await collection.find(query).to_list(length=length)

    async def aggregate(
        self,
        feature: str,
        pipeline: Any,
    ) -> list:
        collection: AsyncIOMotorCollection = self._registry[feature]
        return await collection.aggregate(pipeline=pipeline).to_list(length=None)

    async def insert_one(
        self,
        feature: str,
        document: dict,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        return await collection.insert_one(document=document)

    async def update_one(
        self,
        feature: str,
        query: dict,
        update: dict,
        upsert: bool = False,
        *,
        id: Any = None,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        if id is not None:
            return await collection.update_one({ID: id}, update=update, upsert=upsert)
        return await collection.update_one(query, update=update, upsert=upsert)

    async def update_many(
        self,
        feature: str,
        query: dict,
        update: dict,
        upsert: bool = False,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        return await collection.update_many(query, update=update, upsert=upsert)

    async def delete_one(
        self,
        feature: str,
        query: dict,
        *,
        id: Any = None,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        if id is not None:
            return await collection.delete_one({ID: id})
        return await collection.delete_one(query)

    async def delete_many(
        self,
        feature: str,
        query: dict,
    ):
        collection: AsyncIOMotorCollection = self._registry[feature]
        return await collection.delete_many(query)
