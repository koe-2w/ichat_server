from typing import List, Optional
from datetime import datetime
import asyncio
import ssl
import struct

from src.net.schemas import (
    AuthCode,
    InputPack,
    Chat,
    TaskQueue, 
    Message,
    EndPoints,
    User, 
    UploadFile
)
from src.crypto.secure import get_id
from src.net.transfer import processing_uploadfile
from src.net.datamanager import DataManager
from src.net.auth import verify
from src.db.services import PgService
from src.net.access_check import AccessValidator
from src.net.encoding import serialize_json
from src.net.setting import Setting
from src.config import config
from src.logger import Logger

import src.net.utils as utils

   



class Server:
    def __init__(self,
        ip, port, 
    ):
        self.ip: str = ip
        self.port: int = port
        self.count_clients: int = 0
        self.users: dict[str, User] = {}
        self.data_manager = DataManager()

        self.init_endpoint()



    def init_endpoint(self):
        self.endpoints = EndPoints()
        self.endpoints.include_point(name='sync_chats', keys=[], callback=self.sync_chats)
        self.endpoints.include_point(name='sync_messages', keys=[], callback=self.sync_messages)
        self.endpoints.include_point(name='sync_invites', keys=[], callback=self.sync_invites)
        self.endpoints.include_point(name='new_group', keys=['title'], callback=self.new_group)
        self.endpoints.include_point(name='del_chat', keys=['chat_id'], callback=self.del_chat)
        self.endpoints.include_point(name='group_invite', keys=['receiver', 'type', 'title'], callback=self.group_invite)
        self.endpoints.include_point(name='direct_invite', keys=['receiver', 'type', 'title'], callback=self.direct_invite)
        self.endpoints.include_point(name='cancel_invite', keys=['invite_id'], callback=self.cancel_invite)
        self.endpoints.include_point(name='reject_invite', keys=['invite_id'], callback=self.reject_invite)
        self.endpoints.include_point(name='group_join', keys=['invite_id'], callback=self.group_join)
        self.endpoints.include_point(name='direct_join', keys=['invite_id'], callback=self.direct_join)
        self.endpoints.include_point(name='leave', keys=['chat_id'], callback=self.leave)

        self.endpoints.include_point(name='get_users', keys=[], callback=self.get_users)
        self.endpoints.include_point(name='find_user', keys=[], callback=self.find_user)

        self.endpoints.include_point(name='request_uploadfile', keys=['filename', 'size'], callback=self.request_uploadfile)
        self.endpoints.include_point(name='recv_file', keys=['chat_id', 'file',
            'file_id', 'chunk_id', 'data', 'compress', 'total_chunks'
        ], callback=self.recv_file)


    def ssl_context(self):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.options |= (
            ssl.OP_NO_TLSv1 | ssl.OP_NO_TLSv1_1 | ssl.OP_NO_TLSv1_2
        )
        ctx.load_cert_chain(config.TLS_CERT, config.TLS_KEY)

        return ctx


    async def run(self):
        await self.data_manager.load_chats()

        server = await asyncio.start_server(self.handle_client, 
            host=self.ip, port=self.port, 
            ssl=self.ssl_context()
        )
        Logger.info(f'Listening {self.ip}:{self.port}...')

        async with server:
            await server.serve_forever()


    def select_type(self, pack) -> InputPack | Message:
        pack = serialize_json.load_data(pack)

        if pack.get('event') != 'recv_file':
            Logger.debug(pack)

        if pack.get('event') is not None:
            return InputPack(**pack)
                 
        return Message(**pack)


    async def processing_inpack(self, writer: StreamWriter, user_id: str, pack: InputPack, tasks_queue: Dict):
        args = [writer, user_id, pack]
        
        endpoint = self.endpoints.get_point(pack.event, pack.data)
        if endpoint is None:
            return

        if pack.event == 'recv_file':
            args.append(tasks_queue)

        await endpoint.get('callback')(*args)

    
    async def find_user(self, writer: StreamWriter, user_id: str, pack: InputPack):
        result = await PgService.find_user(pack.data['nick'])
        await self.send(writer, utils.pack_data('response_find_user', result))


    async def del_chat(self, writer: StreamWriter, user_id: str, pack: InputPack):
        user = self.users.get(user_id)
        err = await self.data_manager.del_chat(chat, user)

        await self.send(writer, 
            utils.pack_data('response_del_chat', data={
                'err': err, 'chat_id': pack.data['chat_id']
        }))

    async def cancel_invite(self, writer: StreamWriter, user_id: str, pack: InputPack):
        invite_id = pack.data.get('invite_id')

        err = await self.data_manager.cancel_invite(invite_id, user_id)
        await self.send(writer, 
            utils.pack_data('response_cancel_invite', data={
                'err': err, 'invite_id': invite_id
        }))


    async def reject_invite(self, writer: StreamWriter, user_id: str, pack: InputPack):
        invite_id = pack.data.get('invite_id')
        invite = await PgService.get_invite(invite_id)

        err = await self.data_manager.reject_invite(invite, user_id)
        await self.send(writer, 
            utils.pack_data('response_reject_invite', data={
                'err': err, 'invite_id': invite_id
        }))

        if not err and self.users.get(invite['receiver']):
            await self.send(writer, 
                utils.pack_data('reject_invite', data={
                    'invite_id': invite_id
            }))


    async def new_group(self, writer: StreamWriter, user_id: str, pack: InputPack):
        chat = self.create_chat(
            title=title, 
            members={user.user_id: user.nick}, owners=[user.user_id], 
            type_='group'
        )
        user = self.users.get(user_id)
        err = await self.data_manager.new_group(user, pack.data['title'], chat)

        await self.send(writer, 
            utils.pack_data('response_new_group', data={
                'err': err, 'chat': chat
        }))

    async def leave(self, writer: StreamWriter, user_id: str, pack: InputPack):
        chat = self.chats.get(pack.data['chat_id'])

        err = await self.data_manager.leave(chat, user_id)
        await self.send(writer, 
            utils.pack_data('response_leave', data={
                'err': err, 'chat_id': pack.data['chat_id']
        }))

        if not err:
            await self.send_to_chat(chat.chat_id, 
                user_id, utils.pack_data('leave', data=pack.__dict__)
            )

    
    async def direct_invite(self, writer: StreamWriter, user_id: str, pack: InputPack):
        invite = pack.data['invite']

        err = await self.data_manager.direct_invite(invite)
        peer = self.users.get(pack.data['receiver'])
                                                                       
        await self.send(writer, 
            utils.pack_data('response_invite', data={
                'err': err, 'invite': invite
        }))

        if not err and peer is not None:
            await self.send(peer.writer, utils.dump_object(pack))

    async def group_invite(self, writer: StreamWriter, user_id: str, pack: InputPack):
        invite = pack.data['invite']

        err = await self.data_manager.group_invite(invite)
        peer = self.users.get(pack.data['receiver'])
                                                                       
        await self.send(writer, 
            utils.pack_data('response_invite', data={
                'err': err, 'invite': invite
        }))

        if not err and peer is not None:
            await self.send(peer.writer, utils.dump_object(pack))

    async def direct_join(self, writer: StreamWriter, user_id: str, pack: InputPack):
        user = self.users.get(user_id)
        chat = self.create_chat(
            title=pack.data['title'], 
            members={user_id: user.nick}, owners=[user_id], 
            type_='group'
        )
        err = await self.data_manager.direct_invite(pack.data['invite_id'], user_id, chat)

        data = {'err': err, 'invite_id': invite['invite_id'], 'chat': chat}
        await self.send(writer, utils.pack_data('response_join', data=data))

        peer = self.users.get(invite['receiver'])

        if not err and peer:
            del data['err']
            await self.send(peer.writer, utils.pack_data('direct_join', data=data))

    
    async def group_join(self, writer: StreamWriter, user_id: str, pack: InputPack):
        user = users.get(user_id)
        message = Message.create_message(chat.chat_id, '0', nick, 'A new user juined')        
        err = await self.data_manager.group_join(pack.data['invite_id'], user, message)
        
        await self.send(writer, 
            utils.pack_data('response_join', data={
                'err': err, 'invite_id': invite_id, 'chat': chat.__dict__    
        }))

        if not err:
            await self.send_to_chat(chat.chat_id, '', 
                utils.pack_data('group_join', data={
                    'invite_id': invite_id, 'message': message.__dict__
            }))
    
        
    async def get_users(self, writer: StreamWriter, user_id: str, pack: InputPack):
        result = await PgService.get_users(user_id)
        await self.send(writer, utils.pack_data('response_list_users', result))

    
    async def sync_invites(self, writer: StreamWriter, user_id: str, pack):
        result = await PgService.get_invites(user_id)
        await self.send(writer, utils.pack_data('sync_invites', result))
    

    async def sync_messages(self, writer: StreamWriter, user_id: str, pack: InputPack):
        chats = await PgService.get_user_chats(user_id)
        err = AccessValidator.sync_messages(pack.data.get('chats'), chats)
        if err:
            return

        async for data in PgService.sync_messages(user_id, pack.data['chats']):
            await self.send(writer, data)


    async def sync_chats(self, writer: StreamWriter, user_id: str, pack):
        def get_chats():
            chats_ = []
            for chat in self.data_manager.chats.values():
                if chat.members.get(user_id):
                    chats_.append(chat.__dict__) 
            return chats_ 

        chats = get_chats()
        data = utils.pack_data('sync_chats', chats)

        await self.send(writer, data)

    async def handle_message(self, writer: StreamWriter, user_id: str, message: Message):
        members = self.chats.get(message.chat_id).members 
        user = self.users.get(user_id)

        err = await self.data_manager.message(user, message, members)
        if err:
            return

        message.time = str(message.time)
        await self.send_to_chat(message.chat_id, '', serialize_json.dump_object(message))

    
    async def request_uploadfile(self, writer: StreamWriter, user_id: str, pack: InputPack):
        result = AccessValidator.upload_file(pack.data)
        await self.send(writer, utils.pack_data('response_uploadfile', result))
    
    async def recv_file(self, writer: StreamWriter, user_id: str, pack: InputPack, tasks_queue: Dict):
        if self.data_manager.get_chat(pack.data['chat_id']) is None:
            Logger.error('Not valid chat_id')
            return 

        if pack.data['file']['total_chunks'] > setting.MAX_COUNT_CHUNKS:
            Logger.error('This file size > MAX_FIZE_SIZE %s')
            return

        file = UploadFile(**pack.data['file'])
        await processing_uploadfile(file, pack.data['chat_id'], tasks_queue)

    async def send_file_metadata(self, writer: StreamWriter, user_id: str, pack):
        file = FileManager(pack.data['file_id']).get_file()
        if file is None:
            Logger.error('File is not exists %s' % pack.data['file_id'])

        await self.send(writer, 
            utils.pack_data('response_fileinfo', data={
                'err': file.exception(), 'file': file.file
        }))


    async def send_file(self, writer: StreamWriter, pack: InputPack):
        file = FileManager(pack.data['file_id']).get_file()
        if file is None:
            Logger.error('File is not exists %s' % pack.data['file_id']) 
            await self.send(writer, Server.pack_data('response_', data={''}))
            return 
			
        async for data in read_file(file.name, chunk_id=1):
            await self.send(writer, utils.pack_data('file', data=data))

            await asyncio.sleep(0)

    async def handle_pack(self, writer: StreamWriter, pack, user_id: str, tasks_queue: dict[str, TaskQueue]):
        pack = self.select_type(pack)
        
        if isinstance(pack, InputPack):
            await self.processing_inpack(writer, user_id, pack, tasks_queue)
            return

        await self.handle_message(writer, user_id, pack)

    async def get_conn_in_chat(self, chat_id) -> List[User]:
        conn_members = []
        for user_id, _ in self.data_manager.get_chat(chat_id).members.items():
            user = self.users.get(user_id)
            if user is None:
                continue

            conn_members.append(user)
        return conn_members

    async def send_to_chat(self, chat_id: str, sender: str, data: bytes):
        conn_members = await self.get_conn_in_chat(chat_id)
        await self.send_all(conn_members, sender, data)

    async def close_conn(self, writer: StreamWriter, tasks_queue: dict[str, TaskQueue]):
        writer.close()
        await writer.wait_closed()

        [q.task_done() for q in tasks_queue.values()]

    def disconn_user(self, user_id: str):
        self.users.pop(user_id)
        self.count_clients -= 1

    async def send(self, writer: StreamWriter, data: bytes) -> None:
        header = struct.pack(">I", len(data))

        writer.write(header)
        writer.write(data)
        await writer.drain()

    async def send_special(self, writer: SteramWriter, data: bytes):
        writer.write(data)
        await writer.drain()

    async def send_all(self, users: List[User], sender_id: str, data: bytes) -> None:
        for user in users:
            if user.user_id == sender_id:
                continue
            
            try:
                await self.send(user.writer, data)
            except ConnectionError:
                Logger.error(f'{user.user_id};{user.nick}')

    async def receive_pack(self, reader: StreamReader):
        response = await reader.read(4)
        if response == b'':
            raise ConnectionError('Host reset connection')

        (n,) = struct.unpack(">I", response)

        if n > Setting.MAX_BUFF_SIZE:
            raise ValueError('Length received buffer > MAX_BUFF')
        return await reader.readexactly(n)  

    def update_users(self, user):
        self.users.update({user.user_id: user})
        self.count_clients += 1

    async def read_auth_pack(self, reader: StreamReader):
        data = await reader.read(256)
        return serialize_json.load_data(data)

    async def authorization(self, reader: StreamReader, writer: StreamWriter, addr: str):
        pack = await self.read_auth_pack(reader)
        if pack is None:
            return

        user = pack.get('user')
        Logger.info(f'Receive verify requst {addr} -> {user['user_id']}')

        result = await verify(user, pack['auth_code'])
        await self.send_special(writer, utils.dump_data(result))

        if result['status'] != 'ok':
            return 

        return User(user['user_id'], user['nick'], writer=writer)


    async def handle_client(self, reader: StreamReader, writer: StreamWriter):
        if self.count_clients >= Setting.MAX_COUNT_CLIENTS:
            await self.close_conn(writer, {}) 
            return

        addr = writer.get_extra_info('peername')
        tasks_queue: dict[str, TaskQueue] = {}

        user = await self.authorization(reader, writer, addr)
        if user is None:
            await self.close_conn(writer, {})
            return

        self.update_users(user)
        
        while True:
            pack = await self.receive_pack(reader)
            Logger.info(f'Receive {len(pack)} bytes from {writer.get_extra_info('peername')}')

            await self.handle_pack(writer, pack, user.user_id, tasks_queue)

        await self.close_conn(writer, tasks_queue)
        self.disconn_user(user.user_id)

        Logger.info(f'Connection is closed -> {addr}')
            
