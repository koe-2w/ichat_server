from contextlib import asynccontextmanager

from fastapi import (
    FastAPI, 
    Request
)
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
import uvicorn

from app.api.main import api_router
from app.config import Config 
from app.db.adapter import PostgreAdapter



@asynccontextmanager
async def lifespan(app: FastAPI):
    await PostgreAdapter.init_db()
    yield

    await PostgreAdapter.free()


app = FastAPI(
    title="ew",
    lifespan=lifespan
    #docs_url=None, 
    #redoc_url=None,
)

#app.add_middleware(
#    CORSMiddleware,
#    allow_origins=["http://127.0.0.1:8000"],
#    allow_credentials=True,
#    allow_methods=["GET"],
#    allow_headers=["Access-Control-Allow-Headers", 'Content-Type', 'Access-Control-Allow-Origin'],
#)



app.include_router(api_router)


