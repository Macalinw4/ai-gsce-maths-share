from typing import List, Optional, Dict
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session
from database import get_session
from models import Attempt, Question
from services.mastery import update_mastery_batch

router = APIRouter(prefix="/attempts", tags=["attempts"])

class AttemptIn(BaseModel):
    user_id: int
    question_id: int
    is_correct: Optional[bool] = None
    score: Optional[float] = None
    answer_exact: Optional[str] = None
    answer_decimal: Optional[float] = None
    attempt_index: Optional[int] = None
    work_json: Optional[str] = None

class AttemptBatchIn(BaseModel):
    user_id: int
    attempts: List[AttemptIn]

@router.post("")
def log_attempts(payload: AttemptBatchIn, db: Session = Depends(get_session)):
    topic_scores: Dict[int, float] = {}
    for a in payload.attempts:
        db.add(Attempt(
            user_id=a.user_id, question_id=a.question_id,
            is_correct=a.is_correct, score=a.score,
            answer_exact=a.answer_exact, attempt_index=a.attempt_index,
            work_json=a.work_json
        ))
        q = db.get(Question, a.question_id)
        if q:
            s = a.score if a.score is not None else (1.0 if a.is_correct else 0.0)
            topic_scores[q.topic_id] = max(topic_scores.get(q.topic_id, 0.0), float(s))
    db.commit()
    updated = update_mastery_batch(db, user_id=payload.user_id, topic_scores_0_1=topic_scores)
    return {"saved": len(payload.attempts), "mastery_updated": updated}
