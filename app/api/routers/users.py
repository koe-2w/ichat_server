from typing import Annotated
import json

from fastapi import (
    FastAPI,
    APIRouter,
    Request, 
    Depends
)
from fastapi.responses import JSONResponse

from app.db.services import PgService
from app.api.deps import get_current_user
from app.api.schemas import User
from app.api.secure import create_access_token


router = APIRouter(prefix='/users')


@router.get("/get_users", response_class=JSONResponse)
async def get_users(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
):
    users = await PgService.get_users(user_id)
    return users
    

@router.get("/find", response_class=JSONResponse)
async def find_user(request: Request,
    user_id: Annotated[str, Depends(get_current_user)],
    nick: str
): 
    users = await PgService.find_users(nick)
    return users

@router.get("/sign_in", response_class=JSONResponse)
async def sign_in(request: Request, user_id: str, key: str): 
    user = await PgService.get_user(user_id, key)
    if user is None:
        return {'message': "Invalid data"}
    return {"access_token": create_access_token(data={'sub': user_id})}


@router.post("/sign_up", response_class=JSONResponse)
async def sign_up(request: Request, user: User): 
    result = await PgService.add_user(**user.__dict__)
    return json.dumps({"status": "ok"})
   
    

