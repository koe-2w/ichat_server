from typing import List, Annotated

from fastapi import (
    FastAPI,
    APIRouter,
    Request, 
    Depends,
    Query
)


from app.db.services import PgService
from app.api.deps import get_current_user
from app.net.datamanager import DataManager
from app.net.access_check import AccessValidator
from app.api.schemas import Message, Invite


router = APIRouter(prefix='/chats')


@router.post("/sync_update")
async def sync_update(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    msg_chat_ids: List[tuple]
): 
    chats = await PgService.get_chats(user_id)
    invites = await PgService.get_invites(user_id)

    err = AccessValidator.sync_messages(msg_chat_ids, chats)
    if err:
        return

    new_messages = await PgService.sync_messages(user.user_id, msg_chat_ids)
    return utils.pack_data('sync_update', {
        'chats': chats,
        'invites': invites,
        'messages': new_messages
    })


@router.post("/new_group")
async def new_group(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    title: str
): 
    
    err = await DataManager.new_group(user, pack.data['title'], chat)
    return utils.pack_data('response_new_group', data={'err': err, 'chat': chat })


@router.delete("/del_chat")
async def del_chat(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    chat_id: str
): 
    err = await DataManager.del_chat(chat_id)
    return utils.pack_data('response_del_chat', data={
        'err': err, 'chat_id': chat_id
    })

@router.post("/direct_invite")
async def invite(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    invite: Invite
):
    err = await DataManager.direct_invite(invite)
    return utils.pack_data('response_invite', data={
        'err': err, 'invite': invite
    })

@router.post("/group_invite")
async def group_invite(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    invite_id: str
):
    err = await DataManager.group_invite(invite)
    return utils.pack_data('response_invite', data={
        'err': err, 'invite': invite
    })


@router.post("/reject_invite")
async def reject_invite(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    invite_id: str 
):
    invite = await PgService.get_invite(invite_id)

    err = await DataManager.reject_invite(invite, user.user_id)
    return utils.pack_data('response_reject_invite', data={
        'err': err, 'invite_id': invite_id
    })


@router.post("/cancel_invite")
async def cancel_invite(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    invite_id: str
):
    err = await DataManager.cancel_invite(invite_id, user_id)
    return utils.pack_data('response_cancel_invite', data={
        'err': err, 'invite_id': invite_id
    })
    

@router.post("/leave")
async def leave(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
    chat_id: str 
):
    err = await DataManager.leave(chat_id, user_id)
    return utils.pack_data('response_leave', data={
        'err': err, 'chat_id': chat_id
    })

@router.post("/direct_join")
async def direct_join(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
    invite_id: str
):
    err, chat_id = await DataManager.direct_invite(invite_id, user_id)
    return utils.pack_data('response_join', data={
        'err': err, 'invite_id': invite_id, 'chat_id': chat_id
    })


@router.post("/group_join")
async def group_join(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
    invite_id: str
):
    err = await DataManager.group_join(invite_id, user, message)
    
    return utils.pack_data('response_join', data={
        'err': err, 'invite_id': invite_id, 'chat': chat.__dict__    
    })

@router.post("/send_message")
async def send_message(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
    message: Message
):
    err = await DataManager.message(message, user_id)
    return {"message": "ok"}

