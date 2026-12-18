from enum import Enum


#-------users------------
# user_id varchar(255) primary key
# nick varchar(255)
# key varchar(255)


#--------chats------------
# chat_id varchar(255) primary key
# title varchar(255)
# type varchar(255)

#--------users_chats_______
# chat_id varchar(255) references chats(chat_id) on delete cascase
# user_id varchar(255) references users(user_id) on delete cascase
# owner boolean


#--------messages---------
# message_id varchar(255) primary key
# chat_id varchar(255) references chats(chat_id) on delete cascade
# sender varchar(255) references users(user_id) on delete cascase
# message text
# time timestamp
# type varchar(255)


class SqlQuery(Enum):
    del_chat = "delete from chats where chat_id = $1"
    del_user = "delete from users where user_id = $1"
    del_invite = "delete from invites where invite_id = $1"
    del_member = "delete from user_chats where user_id = $1 and chat_id = $2"

    add_user = "insert into users (user_id, nick, key) values($1, $2, $3)"
    add_chat = "insert into chats (chat_id, title, type) values($1, $2, $3)"
    add_message = "insert into messages (message_id, chat_id, user_id, message, time, type) values($1, $2, $3, $4, $5, $6)"
    add_invite = "insert into invites (invite_id, chat_id, sender, receiver, title, type) values($1, $2, $3, $4, $5, $6)"
    add_member = "insert into user_chats (chat_id, user_id, owner) values($1, $2, $3)"


    user_add_chat = "insert into user_chats (chat_id, user_id, owner) values($1, $2, $3)"

    sign_in = "select nick from users where user_id = $1 and key = $2"
    sign_up = "insert into users (user_id, nick, key) values($1, $2, $3)"

    get_invite = "select invite_id, chat_id, sender, receiver, title, type from invites where invite_id = $1"
    get_invites = "select invite_id, chat_id, sender, receiver, title, type from invites where sender = $1 or receiver = $1"
    get_users = "select user_id, nick from users where user_id != $1"
    find_users = "select user_id, nick from users where nick ILIKE $1"
    get_users_by_id = "select user_id, nick from users where user_id = ANY($1::text[])"

    get_messages_after = """SELECT m.message_id, m.chat_id, m.user_id, u.nick, m.message, m.time::text, m.type FROM messages m
        JOIN users u ON u.user_id = m.user_id 
            WHERE time > (SELECT time FROM messages WHERE message_id = $2) 
            and chat_id = $1 ORDER BY time"""

    get_messages = "select m.message_id, m.chat_id, m.user_id, u.nick, m.message, m.time::text, m.type from messages m join users u on u.user_id = m.user_id where chat_id = $1"
    get_chats = "select chat_id, title, type from chats"
    get_members = "select u.user_id, u.nick, uc.owner from user_chats uc join users u on u.user_id = uc.user_id where uc.chat_id = $1"

    get_user_chats = """
        SELECT c.chat_id, c.title, c.type, uc.owner
        FROM user_chats uc 
            JOIN chats c ON c.chat_id = uc.chat_id WHERE uc.user_id = $1
    """


