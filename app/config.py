import os

class Config:
    postgre: dict[str, str] = {
        'user': os.getenv('db_user') if os.getenv('db_user') else '',
        'passwd': os.getenv('db_passwd') if os.getenv('db_passwd') else '',
        'database': 'shadowsf',
         
    }
    UPLOAD_DIR: str = 'upload_files'

    REDIS_HOST: str = '127.0.0.1'
    REDIS_PORT: int = 8080

    HOST: str = '127.0.0.1'
    PORT: int = 8000
    
    TLS_CERT: str = 'ssl/server.crt'
    TLS_KEY: str = 'ssl/server.key'


config = Config()
assert config.postgre['user'] != ''


