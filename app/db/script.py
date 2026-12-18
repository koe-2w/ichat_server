import asyncio 
import base64, string, json
import secrets, os, hashlib
import random

from datetime import datetime

import asyncpg

from src.crypto.secure import get_id, get_token



script = """
    CREATE TABLE IF NOT EXISTS users (
        user_id varchar(255) primary key,
        nick varchar(255),
        key varchar(255)
    );

    CREATE TABLE IF NOT EXISTS chats (
        chat_id varchar(255) primary key,
        title varchar(255),
        type varchar(255)
    );

    CREATE TABLE IF NOT EXISTS user_chats (
        chat_id varchar(255) references chats(chat_id) on delete cascade,
        user_id varchar(255) references users(user_id) on delete cascade,
        owner boolean
    );

    CREATE TABLE IF NOT EXISTS messages (
        message_id varchar(255) primary key,
        chat_id varchar(255) references chats(chat_id) on delete cascade,
        user_id varchar(255) references users(user_id) on delete cascade, 
        message text,
        time timestamp,
        type varchar(255)
    );

    CREATE TABLE IF NOT EXISTS invites (
        invite_id varchar(255) primary key,
        chat_id varchar(255),
        sender varchar(255) references users(user_id) on delete cascade, 
        receiver varchar(255) references users(user_id),
        title varchar(255),
        type varchar(255)
    );
"""

insert_user = "INSERT INTO users (user_id, nick, key) VALUES($1, $2, $3)"
insert_chat = "INSERT INTO chats (chat_id, title, type) VALUES($1, $2, $3)"
insert_user_chats = "INSERT INTO user_chats (chat_id, user_id, owner) VALUES($1, $2, $3)"
insert_message = "INSERT INTO messages (message_id, chat_id, author, message, time, type) VALUES($1, $2, $3, $4, $5, $6)"

query = {
    'messages': insert_message,
    'users': insert_user,
    'chats': insert_chat,
    'user_chats': insert_user_chats
}

def get_words():
    with open('src/db/words', 'r') as file:
        return file.read().split('\n')

def get_nicks():
    with open('src/db/nicknames.txt', 'r') as file:
        return file.read().split('\n')


class GenData:
    users = []
    chats = []
    words = [] #get_words()
    nicks = get_nicks()


    @staticmethod
    def get_string(n = 6):
        return ''.join([random.choice(string.ascii_letters + string.digits) for i in range(n)])


    @classmethod
    def get_message(cls):
        return random.choice(cls.words)

    @staticmethod
    def get_user():
        user_id = get_id()
        nick = random.choice(nicks)
        key = get_token()

        return (user_id, nick, key)

    @staticmethod 
    def get_chat(): 
        chat_id = GenData.get_id()
        title = GenData.get_string()
        type_ = random.choice(['private', 'group'])

        return (chat_id, title, type_)

    @classmethod 
    def gen_messages(cls): 
        messages = []

        for chat in cls.chats:
            for i in range(10):
                user = random.choice(cls.users) 
                time = str(datetime.now())
                message = GenData.get_message()
                messages.append((get_id(), chat[0], user[0], message, time, 'text'))

        return messages

    @classmethod
    def gen_user_chats(cls):
        user_chats = []

        for chat in cls.chats:
            members = cls.users.copy() 

            owner = True
            user = random.choice(members) 

            if chat[2] == 'private':
                members.remove(user)
                user1 = random.choice(members)
                
                user_chats.append((chat[0], user[0], True))
                user_chats.append((chat[0], user1[0], True))
            else:
                for i in range(3):
                    user_chats.append((chat[0], user[0], owner))
                    owner = False
                    
                    members.remove(user)
                    user = random.choice(members) 

        return user_chats

    
    @classmethod
    def generate_data(cls):
        for i in range(7):
            cls.users.append(GenData.get_user())
            cls.chats.append(GenData.get_chat())
           
        user_chats = GenData.gen_user_chats()
        messages = GenData.gen_messages()

        data = {'users': cls.users, 'chats': cls.chats, 'user_chats': user_chats, 'messages': messages} 

        with open('src/db/data.txt', 'w', encoding='utf-8') as file:
            file.write(json.dumps(data))


#GenData.generate_data()

def read_data():
    with open('src/db/data.txt', 'r') as file:
        return json.load(file) 



async def main():
    conn = await asyncpg.connect('postgresql://postgres:lirik1_4@localhost/shadowsf')

    try:
        async with conn.transaction():
            statements = [s.strip() for s in script.split(';') if s.strip()]

            for statement in statements:
                await conn.execute(statement)

#            data = read_data()
#
#            for key in data.keys():
#                if key == 'messages':
#                    for item in data[key]:
#                        item[4] = datetime.strptime(item[4], '%Y-%m-%d %H:%M:%S.%f')
#
#                await conn.executemany(query[key], data[key])
#
        print('[+] Create complited')
    except Exception as ex:
        print(ex)

    await conn.close()


asyncio.run(main())

