from contextlib import suppress
from typing import Dict
import json


def noexcept(func):
    def wrapper(*args, **kwargs):
        with suppress(Exception):
            return func(*args, **kwargs)
        return 
    return wrapper

@noexcept
def load_data(data: bytes) -> Dict:
    return json.loads(data.decode())

@noexcept
def dump_object(obj: object) -> bytes:
    return json.dumps(obj.__dict__).encode()

@noexcept
def dump_data(data: Dict) -> bytes:
    return json.dumps(data).encode()


@noexcept
def dump(data: Dict) -> str:
    return json.dumps(data)


