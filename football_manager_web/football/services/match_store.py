# -*- coding: utf-8 -*-
"""
football.services.match_store - Lưu trạng thái trận đấu live trong database (bảng live_matches).

Vì sao không lưu trong RAM hay /tmp? Trên Vercel mỗi request có thể chạy ở một máy chủ khác nhau,
RAM và /tmp của máy này máy kia không nhìn thấy -> trận đấu "biến mất" giữa chừng.
Lưu trong DB thì máy nào cũng đọc được (khi FM_DB_URI/DATABASE_URL trỏ tới Postgres dùng chung).
Session cookie chỉ giữ match_id nên không bao giờ tràn giới hạn 4KB.
"""
import json
import uuid
from datetime import datetime, timedelta

from football.models import LiveMatch, db


class LiveMatchStore:
    def __init__(self, ttl_hours=6):
        self._ttl = timedelta(hours=ttl_hours)

    def _cleanup_expired(self):
        try:
            LiveMatch.query.filter(LiveMatch.updated_at < datetime.utcnow() - self._ttl).delete()
        except Exception:
            db.session.rollback()

    def create(self, match_state):
        self._cleanup_expired()
        match_id = uuid.uuid4().hex
        db.session.add(LiveMatch(id=match_id, state=json.dumps(match_state, ensure_ascii=False)))
        db.session.commit()
        return match_id

    def get(self, match_id):
        if not match_id:
            return None
        row = db.session.get(LiveMatch, str(match_id))
        if not row:
            return None
        try:
            return json.loads(row.state)
        except (TypeError, ValueError):
            return None

    def save(self, match_id, match_state):
        if not match_id:
            return
        row = db.session.get(LiveMatch, str(match_id))
        data = json.dumps(match_state, ensure_ascii=False)
        if row:
            row.state = data
            row.updated_at = datetime.utcnow()
        else:
            db.session.add(LiveMatch(id=str(match_id), state=data))
        db.session.commit()

    def delete(self, match_id):
        if not match_id:
            return
        row = db.session.get(LiveMatch, str(match_id))
        if row:
            db.session.delete(row)
            db.session.commit()


match_store = LiveMatchStore()
