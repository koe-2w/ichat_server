from typing import Dict, List, Iterator, Awaitable

from app.db.adapter import (
    execute, 
    execute_it, 
    PostgreAdapter
)
from app.net.schemas import Message
from app.crypto.secure import get_hash, get_id

import app.net.utils as utils


class PgService:
    @staticmethod
    async def get_user(user_id: str, key: str):
        return await execute(PostgreAdapter.get_user, user_id, get_hash(key))

    @staticmethod
    async def get_users(user_id: str) -> Dict:
        users = await execute(PostgreAdapter.get_users, user_id)
        return utils.record_to_dict(users) 

    @staticmethod
    async def find_users(nick: str) -> Dict:
        users = await execute(PostgreAdapter.find_users, nick)
        return utils.record_to_dict(users) 


    @staticmethod
    async def get_invites(user_id: str) -> Dict:
        invites = await execute(PostgreAdapter.get_invites, user_id)
        return utils.record_to_dict(invites)



    @staticmethod
    async def add_user(user_id: str, nick: str, key: str):
        return await execute(PostgreAdapter.add_user, user_id, nick, get_hash(key))


    @staticmethod
    async def get_chats():
        return await execute(PostgreAdapter.get_chats) 

    @staticmethod
    async def get_user_chats(user_id: str):
        return await execute(PostgreAdapter.get_user_chats, user_id)

    @staticmethod
    async def get_members(chat_ids: List[str]) -> Iterator:
        async for members in execute_it(PostgreAdapter.get_members, chat_ids):
            yield members

    @staticmethod
    async def del_chat(chat_id: str):
        return await execute(PostgreAdapter.del_chat, chat_id) 
    
    @staticmethod
    async def del_invite(invite_id: str):
        return await execute(PostgreAdapter.del_invite, invite_id)
    
    @staticmethod
    async def add_invite(user_id: str, invite: Dict):
        return await execute(PostgreAdapter.add_invite, invite)

    @staticmethod
    async def del_member(chat_id: str):
        return await execute(PostgreAdapter.del_member, user_id, chat_id)
        

    @staticmethod
    async def get_invite(invite_id: str):
        return await execute(PostgreAdapter.get_invite, invite_id)

    @staticmethod 
    async def create_chat(chat: Dict):
        return await execute(PostgreAdapter.create_chat, chat['chat_id'], chat['title'], chat['type'], chat['members'], chat['owners'])

    @staticmethod
    async def get_users_by_id(user_ids: List[str]):
        return await execute(PostgreAdapter.get_users_by_id, owners)

    @staticmethod
    async def direct_join(invite_id: str, chat: Dict):
        err = await PgService.create_chat(chat)
        if err is not None:
            return 1
        return await execute(PostgreAdapter.del_invite, invite_id)

    @staticmethod
    async def add_message(message: Message):
        return await execute(PostgreAdapter.add_message, message)

    @staticmethod
    async def group_join_data(message: Message, invite_id: str):
        err = await execute(PostgreAdapter.add_member, chat_id, user_id)
        if err is not None:
            return 1

        err = await PgService.add_message(message)
        if err is not None:
            return 1

        return await execute(PostgreAdapter.del_invite, invite_id)

    

    @staticmethod
    async def sync_messages(user_id: str, chats: tuple) -> Iterator[Dict]:
        def select_query(chat_id: str, msg_id: str) -> Awaitable:
            if msg_id is None:
                return execute(PostgreAdapter.get_messages, chat_id) 
            return execute(PostgreAdapter.get_messages_after, chat_id, msg_id)

        async def get_messages(chats: tuple) -> tuple:
            for chat_id, msg_id in chats:
                query = select_query(chat_id, msg_id)
                await query
                
                yield (len(query), chat_id)

        chats_ = []
        async for count_messages, chat_id in get_messages(chats):
            data = {'chat_id': chat_id, 'count_messages': count_messages}
            chats_.append(data)

        return utils.pack_data('sync_messages', chats_)

