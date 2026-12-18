from typing import Dict

from app.net.schemas import Chat
from app.net.setting import Setting



class AccessValidator:
    def invite(title: str, records_member: List, user_id: str):
        if title is None or title == '':
            Logger.error('In invite not title')
            return 1

        for record in records_member:
            if record['user_id'] == user_id:
                return

        Logger.critical('Attempt to gain access to someone else`s chat; user_id: %s' % user_id)
        return 1

        
    def join(invite: Dict, user_id: str):
        if invite is None:
            Logger.error('invite not found %s' % invite['invite_id'])
            return 1


    def leave(chat, user):
        if chat is None:
            Logger.error('try remove don`t exists chat_id')
            return 1

        if user is None: # try leave doesn`t my chat
            Logger.critical('Attempt to gain access to someone else’s chat')
            return 1


    def del_chat(chat: Chat, user_id: str, nick: str):
        if chat is None:
            Logger.error(f'This chat_id: {chat.chat_id} is not exists ')
            return 1

        if not user_id in chat.owners:
            Logger.error(f'sender user_id != owners (sender: {user_id}, {cls.user.get(user_id).nick}) chat: {chat.title}')
            return 1

    def sync_messages(chats_to_check: tuple, valid_chats: List[object]):
        valid_chats = [chat['chat_id'] for chat in valid_chats]

        for chat_id, _ in chats_to_check:
            if not chat_id in valid_chats:
                Logger.critical('An attempt to gain access to someone else’s chat')
                return 1



