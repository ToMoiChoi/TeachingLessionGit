# -*- coding: utf-8 -*-
"""
Lưu / nạp game theo passcode. Bản lưu nằm trong database (bảng saved_games) thay vì file data/save_*.json:
trên Vercel thư mục code chỉ đọc nên ghi file bị lỗi, còn /tmp thì mỗi máy chủ một bản và bị xóa khi khởi động lại.
"""
import hashlib
import json
import os

from flask import current_app

from football.models import SavedGame, db


def _hash(passcode):
    return hashlib.sha256(passcode.encode()).hexdigest()


def save_game(data, passcode):
    hashed = _hash(passcode)
    data["passcode_hash"] = hashed
    payload = json.dumps(data, ensure_ascii=False)
    row = db.session.get(SavedGame, hashed)
    if row:
        row.data = payload
    else:
        db.session.add(SavedGame(passcode_hash=hashed, data=payload))
    db.session.commit()
    return hashed


def _load_legacy_file(hashed):
    """Đọc bản lưu kiểu cũ (data/save_*.json) để không mất các save đã có trước đây."""
    folders = {os.path.join(current_app.root_path, 'data'), current_app.config.get('DATA_FOLDER') or ''}
    for folder in folders:
        if not folder or not os.path.isdir(folder):
            continue
        for fname in os.listdir(folder):
            if fname.startswith("save_") and fname.endswith(".json"):
                try:
                    with open(os.path.join(folder, fname), "r", encoding="utf-8") as f:
                        data = json.load(f)
                except (OSError, ValueError):
                    continue
                if data.get("passcode_hash") == hashed:
                    return data
    return None


def load_game(passcode):
    hashed = _hash(passcode)
    row = db.session.get(SavedGame, hashed)
    if not row:
        return _load_legacy_file(hashed)
    try:
        return json.loads(row.data)
    except (TypeError, ValueError):
        return None


def auto_save(data, passcode):
    save_game(data, passcode)
