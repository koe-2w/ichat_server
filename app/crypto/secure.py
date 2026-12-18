import hashlib
import os
import base64
import secrets



def get_hash(data):
    return hashlib.sha3_256(data.encode()).hexdigest()


def get_id(n: int) -> str:
    return os.urandom(n).hex()
    #return base64.b64encode(os.urandom(15)).decode()

def get_token() -> str:
    return secrets.token_hex(20)



