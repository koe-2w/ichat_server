from app.net.schemas import (
    Chat,
    User
)
from app.crypto.secure import get_id
from app.db.services import PgService
from app.net.access_check import AccessValidator
from app.net.encoding import serialize_json
from app.logger import Logger




class DataManager:
    @staticmethod
    def create_chat(self, title: str, members: Dict[str, str], owners: List[str], type_: str):
        chat_id = get_id(10)
        return dict(chat_id=chat_id, 
            title=title, type=type_, owners=owners,
            members=members
        )


    @staticmethod
    async def load_chats(self):
        def get_owners(users):
            return [user['user_id'] for user in users if user['owner']]

        def get_members(data):
            result = {}
            for item in data:
                result.update({item['user_id']: item['nick']})

            return result

        record_chats = await PgService.get_chats()
        if record_chats is None:
            Logger.debug('Not chats')
            return

        chat_ids = [record.get('chat_id') for record in record_chats]
        index = 0

        async for members in PgService.get_members(chat_ids):
            owners = get_owners(members)
            members = get_members(map(dict, members))
            
            #self.chats.update({chat_ids[index]: Chat(members=members, owners=owners, **record_chats[index])})
            index += 1
     
        Logger.debug(f'Chats loaded {len(self.chats)}')


    @staticmethod
    async def del_chat(user_id: str, chat_id: str):
        chat = await PgService.get_chat(chat_id, user_id)
        if not chat:
            return 1

        result = await PgService.del_chat(chat.chat_id)
        if result is not None:
            return 1
        
        Logger.debug(f'chat {chat.title} been remove (chat_id: {chat.chat_id})')

    @staticmethod
    async def reject_invite(invite_id: str, user_id: str):
        invite = await PgService.get_invite_receiver(invite_id, user_id)
        if not invite:
            return 1

        result = await PgService.del_invite(invite_id)

    @staticmethod
    async def leave(chat_id: str, user_id: str):
        result = await PgService.exists_member(chat_id, user_id)
        if result:
            Logger.error('This user_id not in chat; user_id: %s' % user_id)
            return 1

        result = await PgService.del_member(chat.chat_id, user_id)
        if result is not None:
            return 1


    @staticmethod
    async def cancel_invite(invite_id: str, user_id: str):
        invite = await PgService.get_invite_sender(invite_id)
        if invite:
            Logger.error('This pair (invite_id, user_id) is not exists or permission denied -> (%s %s)' % (invite_id, user_id))
            return 1

        await PgService.del_invite(invite_id)

    @staticmethod
    async def new_group(title: str, user: User):
        chat = Chat.create(
            title=title, 
            members={user.user_id: user.nick}, owners=[user.user_id], 
            type_='group'
        )
        if not chat:
            return 1
        
        result = await PgService.create_chat(chat)


    #@staticmethod
    #async def group_invite(invite: Dict):
    #    chat = await PgService.get_chat(invite['invite_id'])
    #    members = await PgService.get_members(invite['chat_id'])

    #    err = AccessValidator.invite(members)
    #    if err:
    #        return 1

    #    invite['invite_id'] = get_id(5)
    #    invite['sender'] = user_id
    #    invite['title'] = chat.title

    #    result = await PgService.add_invite(invite)

    @staticmethod
    async def invite(invite: Dict, user_id: str):
        members = await PgService.get_members(invite['chat_id'])

        err = AccessValidator.invite(members)
        if err:
            return 1
            
        invite['invite_id'] = get_id(5)
        invite['sender'] = user_id
        invite['chat_id'] = ''

        result = await PgService.add_invite(invite)

    @staticmethod
    async def direct_join(invite_id: str, user_id: str, chat: Chat):
        invite = await PgService.get_invite(invite_id) 
        if not invite:
            return 1

        chat = self.create_chat(
            title=invite['title'], 
            members={
                invite['sender_id']: invite['sender_nick'], 
                invite['receiver_id']: invite['receiver_nick']
            }, owners=invite['owners'], 
            type_='group'
        )

        owners = [invite['sender'], invite['receiver']]
        users = await PgService.get_users_by_id(owners)
        members = [{user['user_id']: user['nick']} for user in users]

        result = await PgService.direct_join(invite)


    @staticmethod
    async def group_join(invite_id: str, user: User, message: Message):
        invite = await PgService.get_invite(invite_id, user_id) 
        if not invite:
            return 1

        message = Message.create(chat.chat_id, '0', '', f'A new user juined {user.nick}')        

        result = await PgService.group_join(message, invite_id)

    @staticmethod
    async def message(message: Message, user_id: str):
        result = await PgService.exists_member(message.chat_id, user_id)
        if not result:
            Logger.critical('try send message to some chat')
            return 1
        
        message.init_data(user_id, nick)
        await PgService.add_message(message)


