from collections import defaultdict, deque

# Memory hanya untuk demo lokal; hilang ketika server restart.
_HISTORY = defaultdict(lambda: deque(maxlen=12))
_PENDING = {}


def get_history(conversation_id):
    return list(_HISTORY[conversation_id])


def add_message(conversation_id, role, text):
    _HISTORY[conversation_id].append({"role": role, "text": text})


def set_pending(conversation_id, payload):
    _PENDING[conversation_id] = payload


def get_pending(conversation_id):
    return _PENDING.get(conversation_id)


def clear_pending(conversation_id):
    _PENDING.pop(conversation_id, None)


def clear_history(conversation_id):
    """Hapus riwayat dan aksi tertunda untuk satu percakapan."""
    _HISTORY.pop(conversation_id, None)
    clear_pending(conversation_id)


def reset_memory(conversation_id):
    """Alias eksplisit untuk memulai memory percakapan dari keadaan kosong."""
    clear_history(conversation_id)
