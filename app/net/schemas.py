from enum import IntEnum, verify, UNIQUE
from typing import Optional
from datetime import datetime
from asyncio import StreamWriter, StreamReader
import asyncio

from app.crypto.secure import get_id
from app.logger import Logger
import app.net.utils as utils



@verify(UNIQUE)
class AuthCode(IntEnum):
    SIGN_UP = 1
    SIGN_IN = 2


       


class Chat:
    def __init__(self, 
        chat_id, title, type, members=[], owners=[]
    ):
        self.chat_id: str = chat_id
        self.title: str = title
        self.type: str = type
        self.members: dict[str, str] = members # dict(user_id, nick)
        self.owners: List[str] = owners # list user_id

    @classmethod
    def create(cls, title, type, members, owners):
        if not title:
            return
        return cls(chat_id=get_id(10),
            title=title,
            type=type,
            members=members, owners=owners
        )


class InputPack:
    def __init__(self, event, data = None):
        self.event: str = event
        self.data: dict = data

class Message:
    def __init__(self, chat_id, nick, user_id, message, time, type, message_id=None):
        self.message_id: str = message_id
        self.chat_id: str = chat_id
        self.user_id: str = user_id
        self.nick: str = nick
        self.message: str = message
        self.time: str = time
        self.type: str = type

    def init_data(self, user_id: str, nick: str):
        self.message_id = get_id(10)
        self.user_id = user_id
        self.nick = nick
        self.type = 'text'
        self.time = datetime.now()


    @classmethod
    def create(cls, chat_id: str, user_id: str, nick: str, message: str):
        message_id = get_id(10)
        return cls(message_id=message_id, chat_id=chat_id, 
            user_id=user_id, nick=nick, 
            message=message, time=datetime.now(), 
            type='text'
        )


class AuthPack:
    def __init__(self, user, auth_code):
        self.user: Dict = user 
        self.auth_code: int = auth_code


class User:
    def __init__(self, user_id, nick = None, key = None, writer = None):
        self.user_id: str = user_id
        self.nick: Optional[str] = nick
        self.writer: Optional[asyncio.StreamWriter] = writer

    @property
    def is_online(self):
        return self.writer is None




