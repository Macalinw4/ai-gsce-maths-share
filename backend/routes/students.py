from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from database import get_session
from models import StudentMastery, Topic

router = APIRouter(prefix="/students", tags=["students"])

@router.get("/{user_id}/mastery")
def get_mastery(user_id: int, db: Session = Depends(get_session)):
    rows = db.exec(
        select(StudentMastery, Topic)
        .join(Topic, Topic.id == StudentMastery.topic_id)
        .where(StudentMastery.user_id == user_id)
    ).all()
    return [
        {"topic_id": t.id, "topic_key": t.key, "topic_name": t.name,
         "value_0_100": m.value_0_100, "updated_at": m.updated_at}
        for (m, t) in rows
    ]
