from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from sqlmodel import Session, select
from database import get_session
from models import Topic
from services.adaptive import pick_questions
from services.events import log_event, papers_generated_today, is_pro

router = APIRouter(prefix="/practice", tags=["practice"])
FREE_DAILY_SETS = 5  # separate cap if you like

class PracticeReq(BaseModel):
    examBoard: str = "AQA"
    topicId: Optional[int] = None
    topicKey: Optional[str] = None   # allow key OR id
    count: int = 10
    targetDifficulty: Optional[int] = None

@router.post("/generate")
def generate_practice(payload: PracticeReq, db: Session = Depends(get_session)):
    user_id = 1  # replace with auth later

    # (optional) enforce separate cap for practice
    if not is_pro(db, user_id):
        used = papers_generated_today(db, user_id)  # reuse or make a new counter
        if used >= FREE_DAILY_SETS:
            raise HTTPException(
                status_code=402,
                detail={"message": "Daily free practice limit reached.", "limit": FREE_DAILY_SETS, "used": used},
            )

    # resolve topic id
    topic_ids: List[int] = []
    if payload.topicId:
        topic_ids = [payload.topicId]
    elif payload.topicKey:
        t = db.exec(select(Topic).where(Topic.key == payload.topicKey)).one_or_none()
        if not t:
            raise HTTPException(status_code=404, detail=f"Unknown topic key: {payload.topicKey}")
        topic_ids = [t.id]
    else:
        raise HTTPException(status_code=400, detail="Provide topicId or topicKey.")

    board = (payload.examBoard or "AQA").upper()

    qs = pick_questions(
        db=db,
        user_id=user_id,
        topics_filter=topic_ids,                 # required for practice
        count=payload.count,
        target_difficulty=payload.targetDifficulty,
        days_back_avoid=7,
        resurface_wrong_weight=0.35,
        board_lock=board,
        use_filter="topic",                     # <— only topic/both pool
    )
    if not qs:
        raise HTTPException(status_code=404, detail="No practice questions available for that topic/board.")

    log_event(db, user_id, "PRACTICE_GENERATED", {
        "count": len(qs), "board": board, "topic_ids": topic_ids, "target_difficulty": payload.targetDifficulty
    })

    return {
        "meta": {
            "examBoard": board,
            "topicIds": topic_ids,
            "count": len(qs),
        },
        "questions": [
            {"id": q.id, "topic_id": q.topic_id, "difficulty": q.difficulty, "prompt": q.prompt}
            for q in qs
        ],
    }
