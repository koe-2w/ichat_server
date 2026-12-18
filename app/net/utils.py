from typing import Any
import os

from app.net.encoding.serialize_json import dump_data
from app.net.setting import Setting



def record_to_dict(records):
    return list(map(dict, records))

def pack_data(event: str, data: Any):
    return dump_data({'event': event, 'data': data})

def get_keys(data):
     keys = []
     for k, v in data.items():
         if isinstance(v, dict):
             keys = keys + get_keys(v)
         keys.append(k)
     return keys


class FileManager:
    def __init__(self, name):
        self.name = name
        self.path = 'tests/media'
        self.exception = None
        self.file = {}

    def get_file(self) -> bool:
        if os.path.isfile(os.path.join(self.path, self.name)):
            self.file.update({'file_id': self.name, 'size': self.size, 'total_chunk': self.total_chunk})
            return self

        self.exception = 'File not exists'

    @property
    def size(self):
        return os.stat(os.path.join(self.path, self.name)).st_size

    @property
    def total_chunk(self):
        return self.size / Setting.CHUNK_SIZE



