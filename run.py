import uvicorn

from app.config import Config 
from app.main import app



uvicorn.run(app, 
    host=Config.HOST, port=Config.PORT,
    ssl_keyfile='ssl/server.key',
    ssl_certfile='ssl/server.crt'
)
