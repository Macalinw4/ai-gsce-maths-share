# backend/services/adaptive.py

from typing import List, Optional, Dict, Set
from datetime import datetime, timedelta

from sqlmodel import Session, select

from models import Question, StudentMastery, Attempt, QuestionUse


# -----------------------------
# Helpers (mastery + recent history)
# -----------------------------
def _topic_mastery_map(db: Session, user_id: int) -> Dict[int, float]:
    """
    Returns {topic_id: mastery(0..100)} for the user.
    Missing topics default to 50 (neutral).
    """
    rows = db.exec(
        select(StudentMastery).where(StudentMastery.user_id == user_id)
    ).all()
    return {r.topic_id: (r.value_0_100 if r.value_0_100 is not None else 50.0) for r in rows}


def _recent_attempted_qids(db: Session, user_id: int, days_back: int = 7) -> Set[int]:
    """
    IDs of questions the user has attempted in the last N days (for repeat-avoid).
    """
    start = datetime.utcnow() - timedelta(days=days_back)
    rows = db.exec(
        select(Attempt.question_id)
        .where(Attempt.user_id == user_id, Attempt.created_at >= start)
    ).all()
    # rows are tuples like: [(qid,), (qid,), ...]
    return {qid for (qid,) in rows if qid is not None}


def _recent_wrong_qids(db: Session, user_id: int, days_back: int = 7) -> Set[int]:
    """
    IDs of questions the user got wrong in the last N days (to resurface for reinforcement).
    """
    start = datetime.utcnow() - timedelta(days=days_back)
    rows = db.exec(
        select(Attempt.question_id)
        .where(
            Attempt.user_id == user_id,
            Attempt.created_at >= start,
            Attempt.is_correct == False,  # noqa: E712
        )
    ).all()
    return {qid for (qid,) in rows if qid is not None}


# -----------------------------
# Main picker
# -----------------------------
def pick_questions(
    db: Session,
    user_id: int,
    topics_filter: Optional[List[int]] = None,
    count: int = 10,
    target_difficulty: Optional[int] = None,   # 1..5 (optional nudge)
    days_back_avoid: int = 7,                  # repeat-avoid window
    resurface_wrong_weight: float = 0.35,      # boost for recently-wrong
    board_lock: Optional[str] = "AQA",         # "AQA" | "OCR" | "Edexcel"
    use_filter: Optional[str] = None,          # "paper" | "topic" | None -> None means both
) -> List[Question]:
    """
    Ranking strategy:
      - Filter by board (if provided) and by use ('paper'/'topic'/both).
      - Optionally filter by topic(s).
      - Exclude questions attempted in the last `days_back_avoid`.
      - Score remaining by:
          * lower topic mastery -> higher priority
          * closeness to target_difficulty (if given)
          * wrong-in-last-N-days boost
    Returns up to `count` questions.
    """

    # --- Gather personal context
    mastery = _topic_mastery_map(db, user_id)
    avoid_qids = _recent_attempted_qids(db, user_id, days_back_avoid)
    wrong_qids = _recent_wrong_qids(db, user_id, days_back_avoid)

    # --- Base query
    stmt = select(Question)

    # board filter (only if column exists — it does in our models)
    if board_lock:
        stmt = stmt.where(Question.board == board_lock)

    # topic filter
    if topics_filter:
        stmt = stmt.where(Question.topic_id.in_(topics_filter))

    # use filter: accept exact use or "both"
    if use_filter in ("paper", "topic"):
        stmt = stmt.where(Question.use.in_([QuestionUse(use_filter), QuestionUse.both]))

    # Fetch candidates
    candidates = db.exec(stmt).all()
    if not candidates:
        return []

    # Exclude recently-attempted
    candidates = [q for q in candidates if q.id not in avoid_qids]
    if not candidates:
        return []

    # --- Scoring
    def score(q: Question) -> float:
        # Prefer weaker topics (lower mastery -> higher priority)
        m = mastery.get(q.topic_id, 50.0)  # 0..100 (default neutral 50)
        mastery_term = (100.0 - m) / 100.0

        # Prefer questions near target difficulty (if provided)
        diff_term = 0.0
        if target_difficulty is not None and q.difficulty is not None:
            # map |Δ| in [0..4] → [1..0] (clip)
            diff_term = 1.0 - min(1.0, abs(int(q.difficulty) - int(target_difficulty)) / 4.0)

        # Resurface recently-wrong to reinforce weak spots
        wrong_boost = resurface_wrong_weight if q.id in wrong_qids else 0.0

        # Weighted sum (tuned for sensible behaviour)
        return 0.6 * mastery_term + 0.3 * diff_term + wrong_boost

    ranked = sorted(candidates, key=score, reverse=True)

    # Clip to requested count
    return ranked[: max(0, int(count))]
