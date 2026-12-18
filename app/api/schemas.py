from enum import IntEnum, verify, UNIQUE
from typing import Optional
from datetime import datetime
from asyncio import StreamWriter, StreamReader
import asyncio

from pydantic import BaseModel

from app.crypto.secure import get_id
from app.logger import Logger



class Invite(BaseModel):
    invite_id: str
    chat_id: str
    title: str
    receiver: str
    sender: str


class User(BaseModel):
    user_id: str 
    nick: str 
    key: str
       


class Chat:
    def __init__(self, 
        chat_id, title, type, members=[], owners=[]
    ):
        self.chat_id: str = chat_id
        self.title: str = title
        self.type: str = type
        self.members: dict[str, str] = members # dict(user_id, nick)
        self.owners: List[str] = owners # list user_id


class Message(BaseModel):
    message_id: str
    chat_id: str
    user_id: str
    nick: str
    message: str
    time: str
    type: str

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


