from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session
from database import get_session
from services.adaptive import pick_questions
from services.events import papers_generated_today, is_pro, log_event
import time, json

router = APIRouter(prefix="/paper", tags=["paper"])
FREE_DAILY_PAPERS = 3


# ---- LEGACY REQUEST SHAPE (what your Swagger shows) ----
class LegacyGenerateReq(BaseModel):
    examBoard: str = "AQA"            # "AQA" | "OCR" | "Edexcel"
    grade: int = 1                    # not used for logic yet
    numQuestions: int = 10
    selectedTopics: List[int] | List[str] | None = None  # allow ids or keys
    includeSolutions: bool = False


@router.post("/generate")
def generate_paper_legacy(payload: LegacyGenerateReq, db: Session = Depends(get_session)):
    user_id = 1  # if you don’t have auth yet; otherwise pull from session/JWT

    # enforce daily cap (unless pro)
    if not is_pro(db, user_id):
        used = papers_generated_today(db, user_id)
        if used >= FREE_DAILY_PAPERS:
            raise HTTPException(
                status_code=402,
                detail={
                    "message": "Daily free paper limit reached.",
                    "limit": FREE_DAILY_PAPERS,
                    "used": used,
                    "upgrade_hint": "Subscribe to unlock unlimited papers."
                },
            )

    # AQA lock: use board from request, default AQA
    board = (payload.examBoard or "AQA").upper()

    # Handle topic filter if caller passed IDs/keys; your DB uses numeric topic_id
    topic_ids: Optional[List[int]] = None
    if payload.selectedTopics:
        # accept ints or strings of ints; ignore non-numeric in this quick adapter
        topic_ids = []
        for t in payload.selectedTopics:
            try:
                topic_ids.append(int(t))
            except Exception:
                pass
        if not topic_ids:
            topic_ids = None

    # pick questions (repeat-avoid + wrong resurfacing)
    qs = pick_questions(
        db=db,
        user_id=user_id,
        topics_filter=topic_ids,
        count=payload.numQuestions,
        target_difficulty=None,
        days_back_avoid=7,
        resurface_wrong_weight=0.35,
        board_lock=board,
        use_filter="paper"
    )
    if not qs:
        raise HTTPException(status_code=404, detail="No questions available for the given criteria.")

    # build legacy-shaped response
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    paper_id = str(int(time.time() * 1000))  # simple unique-ish id

    def q_to_legacy(q):
        meta = {}
        if q.meta_json:
            try:
                meta = json.loads(q.meta_json)
            except Exception:
                meta = {}
        # map to legacy fields; keep sensible defaults
        final_answer = meta.get("answer_exact")
        if final_answer is None and "answer_decimal" in meta:
            final_answer = meta["answer_decimal"]
        steps = meta.get("steps", [])
        marks = meta.get("marks", 1)
        topic_label = meta.get("topic") or ""  # you can store topic key in meta when importing
        grade_band = meta.get("grade_band", "1-3")

        return {
            "qid": f"{paper_id}-{q.id}",
            "display": q.prompt,               # legacy "display" text
            "final_answer": final_answer,
            "steps": steps,
            "marks": marks,
            "topic": topic_label,
            "grade_band": grade_band,
        }

    questions = [q_to_legacy(q) for q in qs]

    # log event for cap/accounting
    log_event(db, user_id, "PAPER_GENERATED", {
        "count": len(questions),
        "board": board,
        "selectedTopics": payload.selectedTopics,
        "grade": payload.grade
    })

    # legacy envelope
    return {
        "paper_id": paper_id,
        "paper": {
            "paper_id": paper_id,
            "meta": {
                "examBoard": board,
                "grade": payload.grade,
                "numQuestions": len(questions),
                "generatedAt": now_iso
            },
            "questions": questions
        }
    }



