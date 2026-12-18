import json

from typing import Annotated

from fastapi import (
    APIRouter,
    Request, 
    UploadFile,
    File,
    Depends
)
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import HTTPException

from app.config import Config
from app.api.deps import get_current_user


router = APIRouter(prefix='/files')


@router.post("/upload")
async def upload(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    file: UploadFile = File(...)
): 
    try:
        with open(f'{Config.UPLOAD_DIR}/{file.filename}', 'wb') as f:
            while contents := file.file.read(1024 * 1024):
                f.write(contents)
    except Exception as ex:
        raise HTTPException(status_code=500, detail='Error')
    finally:
        file.file.close()

    return JSONResponse(content=json.dumps({"status": "ok"}))

    
@router.get('/upload/{file_id}', response_class=FileResponse)
async def get_file(request: Request, 
    user_id: Annotated[str, Depends(get_current_user)],
    file_id: str
):
    return FileResponse(f'{Config.UPLOAD_DIR}/{file_id}')



