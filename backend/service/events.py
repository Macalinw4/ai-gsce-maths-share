# services/events.py
import json
from datetime import datetime
from sqlmodel import Session, select
from models import Event, User

def log_event(db: Session, user_id: int | None, type_: str, payload: dict | None = None):
    e = Event(user_id=user_id, type=type_, payload_json=json.dumps(payload or {}))
    db.add(e)
    db.commit()

def papers_generated_today(db: Session, user_id: int) -> int:
    start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    return db.query(Event).filter(
        Event.user_id == user_id,
        Event.type == "PAPER_GENERATED",
        Event.created_at >= start
    ).count()

def is_pro(db: Session, user_id: int) -> bool:
    u = db.get(User, user_id)
    if not u or not u.prefs_json:
        return False
    try:
        prefs = json.loads(u.prefs_json)
        return prefs.get("plan") == "pro"
    except Exception:
        return False
