from datetime import datetime
from typing import Dict
from sqlmodel import Session, select
from models import StudentMastery

def update_mastery_batch(db: Session, user_id: int, topic_scores_0_1: Dict[int, float], alpha: float = 0.35):
    updated = {}
    for topic_id, s01 in topic_scores_0_1.items():
        s100 = max(0.0, min(100.0, s01 * 100.0))
        m = db.exec(select(StudentMastery).where(
            StudentMastery.user_id==user_id, StudentMastery.topic_id==topic_id
        )).one_or_none()
        if m is None:
            m = StudentMastery(user_id=user_id, topic_id=topic_id, value_0_100=50.0)
            db.add(m)
        v = (1 - alpha) * (m.value_0_100 or 50.0) + alpha * s100
        m.value_0_100 = round(max(0.0, min(100.0, v)), 2)
        m.updated_at = datetime.utcnow()
        db.add(m)
        updated[topic_id] = m.value_0_100
    db.commit()
    return updated
