import asyncpg
#import redis

import json

from app.logger import Logger
from app.db.query import SqlQuery
from app.net.schemas import User, Message
from app.config import config


class RedisAdapter:
    pool = None
    def init_db(cls): ... #redis.ConnectionPool(host=setting.REDIS_HOST, port=REDIS_PORT, db=0)

    async def get_last_msg(chat_id): 
        async with redis.Redis.from_pool(pool) as db:
            return await db.get(chat_id)


class PostgreAdapter:
    pool = None
    chunk_size = 200

    @classmethod
    async def __aenter__(cls):
        cls.pool = await asyncpg.create_pool(host='127.0.0.1', database=config.postgre['database'], user=config.postgre['user'], 
            password=config.postgre['passwd'],
            command_timeout=60
        )

    @classmethod
    async def init_db(cls):
        cls.pool = await asyncpg.create_pool(host='127.0.0.1', database=config.postgre['database'], user=config.postgre['user'], 
            password=config.postgre['passwd'],
            command_timeout=60
        )

    @classmethod
    async def free(cls):
        await cls.pool.close()


    @classmethod
    async def __aexit__(cls, exc_type, exc, tb):
        await cls.pool.close()

    @classmethod
    async def iter_chunks(cls, cur):
        while True:
            chunk = await cur.fetch(cls.chunk_size)
            if chunk == []:
                break

            yield chunk


    @classmethod
    async def add_range(cls, data: tuple): 
        async with cls.pool.acquire() as connection:
            async with connection.transaction():
                await connection.executemany(SqlQuery.add_message.value, data)

    @classmethod
    async def del_member(cls, user_id: str, chat_id: str): 
        async with cls.pool.acquire() as connection:
            await connection.execute(SqlQuery.del_member.value, user_id, chat_id)


    @classmethod
    async def get_messages_after(cls, chat_id: str, message_id: str):
        async with cls.pool.acquire() as conn:
            async with conn.transaction():
                cur = await conn.cursor(SqlQuery.get_messages_after.value, chat_id, message_id)
                
                async for chunk in PostgreAdapter.iter_chunks(cur):
                    yield chunk

    @classmethod
    async def get_messages(cls, chat_id: str): 
        async with cls.pool.acquire() as conn:
            async with conn.transaction():
                cur = await conn.cursor(SqlQuery.get_messages.value, chat_id)
                
                async for chunk in PostgreAdapter.iter_chunks(cur):
                    yield chunk
                
    @classmethod
    async def add_message(cls, message: Message):
        async with cls.pool.acquire() as conn:
            await conn.execute(SqlQuery.add_message.value, 
                message.message_id, message.chat_id, message.user_id, 
                message.message, message.time, message.type
            )

    @classmethod
    async def get_members(cls, chat_ids: List[str]): 
        async with cls.pool.acquire() as conn:
            for chat_id in chat_ids:
                yield await conn.fetch(SqlQuery.get_members.value, chat_id)

    @classmethod
    async def get_user_chats(cls, user_id: str):
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.get_user_chats.value, user_id)

    @classmethod
    async def get_chats(cls): 
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.get_chats.value)

    @classmethod
    async def create_chat(cls, chat_id: str, title: str, type_: str, members: Dict, owners: List[str]):
        async with cls.pool.acquire() as conn:
            async with conn.transaction():
                await conn.execute(SqlQuery.add_chat.value, chat_id, title, type_)
                
                for user_id, _ in members.items():
                    await conn.execute(SqlQuery.user_add_chat.value, chat_id, user_id, user_id in owners)

    @classmethod
    async def del_invite(cls, invite_id):
        async with cls.pool.acquire() as conn:
            await conn.execute(SqlQuery.del_invite.value, invite_id)

    @classmethod
    async def del_chat(cls, chat_id):
        async with cls.pool.acquire() as conn:
            await conn.execute(SqlQuery.del_chat.value, chat_id)

    @classmethod
    async def get_invite(cls, invite_id):
        async with cls.pool.acquire() as conn:
            return await conn.fetchrow(SqlQuery.get_invite.value, invite_id)

    @classmethod
    async def get_invites(cls, user_id):
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.get_invites.value, user_id)


    @classmethod
    async def add_invite(cls, invite):
        async with cls.pool.acquire() as conn:
            await conn.execute(SqlQuery.add_invite.value, 
                invite['invite_id'], invite['chat_id'], invite['sender'], invite['receiver'],
                invite['title'], invite['type']
            )

    @classmethod
    async def add_member(cls, chat_id, user_id):
        async with cls.pool.acquire() as conn:
            async with conn.transaction():
                await conn.execute(SqlQuery.add_member.value, chat_id, user_id, False)

    @classmethod
    async def get_users(cls, user_id):
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.get_users.value, user_id)

    @classmethod
    async def find_users(cls, nick):
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.find_users.value, f'%{nick}%')

    @classmethod
    async def get_users_by_id(cls, user_ids):
        async with cls.pool.acquire() as conn:
            return await conn.fetch(SqlQuery.get_users_by_id.value, user_ids)

    @classmethod
    async def get_user(cls, user_id: str, key: str): 
        async with cls.pool.acquire() as conn:
            return await conn.fetchrow(SqlQuery.sign_in.value, user_id, key)

    @classmethod
    async def add_user(cls, user_id: str, nick: str, hash_key: str): 
        async with cls.pool.acquire() as conn:
            await conn.execute(SqlQuery.sign_up.value, user_id, nick, hash_key)



async def execute_it(func: Callable, *args):
    try:
        async for it in func(*args):
            yield it
    except Exception as ex:
        Logger.error(ex)


async def execute(func: Callable, *args):
    try:
        return await func(*args)
    except Exception as ex:
        Logger.error(ex)

