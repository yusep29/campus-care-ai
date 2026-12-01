import json
import os
from threading import RLock
from config import DATA_DIR

_lock = RLock()

def read_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with _lock, open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json(filename, data):
    path = os.path.join(DATA_DIR, filename)
    temp = path + ".tmp"
    with _lock:
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(temp, path)
