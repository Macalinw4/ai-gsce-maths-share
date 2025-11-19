from __future__ import annotations
import io
import os
import json
import time
import uuid
import random
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, PlainTextResponse
from pydantic import BaseModel, Field

# --- DB bits used only for /topics/list (safe even if empty DB) ---
from sqlmodel import Session, select
from database import create_db_and_tables  # your database.py
from models import Topic  # your models.py

# --- PDF (reportlab) ---
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

# =============================================================================
# App setup
# =============================================================================

app = FastAPI(title="AI GCSE Maths API", version="4.0.0", openapi_url="/openapi.json")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PAPERS_DIR = os.path.join(BASE_DIR, "data", "papers")
os.makedirs(PAPERS_DIR, exist_ok=True)

# =============================================================================
# Question bank (from data/papers_backup)
# =============================================================================

QUESTION_BANK: List[Dict[str, Any]] = []  # flattened, normalised questions


def _normalise_question(raw: Dict[str, Any], board_default: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Take whatever structure the raw question JSON has and normalise it into
    a simple dict we can use everywhere.
    If we really can't find a prompt, return None so we can skip it.
    """

    # Try different common keys for the question text
    prompt = (
        raw.get("prompt")
        or raw.get("question_text")
        or raw.get("text")
        or raw.get("question")
        or raw.get("body")
        or raw.get("q_text")
        or ""
    )
    prompt = str(prompt).strip()
    if not prompt:
        return None  # we genuinely can't use it

    topic = (
        raw.get("topic")
        or raw.get("topic_key")
        or raw.get("raw_topic")
        or raw.get("topicCode")
        or ""
    )
    topic = str(topic).strip() or "unknown"

    # Marks – try to coerce to int, default 1
    marks_raw = raw.get("marks") or raw.get("mark") or 1
    try:
        marks = int(str(marks_raw).strip())
    except Exception:
        marks = 1

    board = raw.get("board") or raw.get("examBoard") or board_default or ""
    board = str(board).strip().upper()

    grade_band = raw.get("grade_band") or raw.get("grade") or raw.get("gradeBand") or None

    # Optional worked-solution fields if they exist
    steps = (
        raw.get("steps")
        or raw.get("solution_steps")
        or raw.get("model_answer_steps")
        or raw.get("working")
        or []
    )
    if isinstance(steps, str):
        steps = [steps]

    final_answer = (
        raw.get("final_answer")
        or raw.get("answer")
        or raw.get("solution")
        or ""
    )

    return {
        "prompt": prompt,
        "topic": topic,
        "marks": marks,
        "board": board,
        "grade_band": grade_band,
        "steps": steps,
        "final_answer": str(final_answer),
    }


def load_question_bank() -> None:
    """
    Load questions from data/papers_backup/*.json.

    Each paper is expected to look roughly like:
    {
      "meta": { "examBoard": "AQA", ... },
      "questions": [ {...}, {...}, ... ]
    }
    """
    global QUESTION_BANK
    QUESTION_BANK = []

    bank_dir = os.path.join(BASE_DIR, "data")
    backup_dir = os.path.join(bank_dir, "papers_backup")

    print(f"[DEBUG] Loading question bank from papers_backup: {backup_dir}")

    if not os.path.isdir(backup_dir):
        print(f"[WARN] papers_backup folder not found at: {backup_dir}")
        return

    count_files = 0
    count_questions = 0

    for fname in os.listdir(backup_dir):
        if not fname.lower().endswith(".json"):
            continue

        fpath = os.path.join(backup_dir, fname)
        count_files += 1

        try:
            with open(fpath, "r", encoding="utf-8") as f:
                obj = json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load {fpath}: {e}")
            continue

        if not isinstance(obj, dict):
            continue

        meta = obj.get("meta") or {}
        board = (
            meta.get("examBoard")
            or meta.get("board")
            or meta.get("exam_board")
            or ""
        )
        board = str(board).strip().upper()

        questions = obj.get("questions") or obj.get("items") or []
        if not isinstance(questions, list):
            continue

        for raw in questions:
            if not isinstance(raw, dict):
                continue

            q = _normalise_question(raw, board_default=board)
            if not q:
                continue

            QUESTION_BANK.append(q)
            count_questions += 1

    print(
        f"[INFO] Scanned {count_files} paper files from papers_backup, "
        f"loaded {count_questions} questions into QUESTION_BANK"
    )


# =============================================================================
# Stub generator (used only if QUESTION_BANK is empty)
# =============================================================================

TOPIC_CODES = [
    "number.percent_of_amount",
    "algebra.linear.twostep",
    "geometry.pythagoras.hyp",
    "stats.mean.small",
]


def _stub_generate_question(topic: str, grade: str) -> Dict[str, Any]:
    """Very simple fallback questions if bank is empty."""
    qid = f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:5]}"

    if topic == "number.percent_of_amount":
        base, p = 150, 20
        return {
            "qid": qid,
            "topic": topic,
            "marks": 2,
            "prompt": f"Find {p}% of £{base}.",
            "steps": [f"{p}% = {p/100}", f"{base} × {p/100} = {base * p / 100}"],
            "final_answer": "30",
        }
    elif topic == "algebra.linear.twostep":
        return {
            "qid": qid,
            "topic": topic,
            "marks": 2,
            "prompt": "Solve 2x + 3 = 9.",
            "steps": ["2x = 6", "x = 3"],
            "final_answer": "3",
        }
    elif topic == "geometry.pythagoras.hyp":
        return {
            "qid": qid,
            "topic": topic,
            "marks": 3,
            "prompt": "Right triangle with legs 6 cm and 8 cm. Find the hypotenuse.",
            "steps": ["c^2 = 6^2 + 8^2 = 36 + 64 = 100", "c = 10 cm"],
            "final_answer": "10 cm",
        }
    elif topic == "stats.mean.small":
        return {
            "qid": qid,
            "topic": topic,
            "marks": 2,
            "prompt": "Find the mean of 4, 7, 9.",
            "steps": ["(4+7+9)/3 = 20/3 ≈ 6.67"],
            "final_answer": "6.67",
        }

    return {
        "qid": qid,
        "topic": topic,
        "marks": 2,
        "prompt": f"Solve a grade {grade} question on {topic}.",
        "steps": [],
        "final_answer": "",
    }


# =============================================================================
# Topic / UI mapping helpers
# =============================================================================

# UI label -> keywords to match against question["topic"]
UI_TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "Percentages": ["percent", "%"],
    "Linear Equations": ["linear", "equation"],
    "Pythagoras": ["pythag"],
    "Averages & Range": ["mean", "median", "mode", "range"],
}


def _filter_bank_by_request(req_topics: List[str], exam_board: str) -> List[Dict[str, Any]]:
    """
    Filter QUESTION_BANK by exam board and topic labels from the UI.
    If there are no matches, we progressively relax the filters.
    """
    if not QUESTION_BANK:
        return []

    # 1) Filter by board
    pool = QUESTION_BANK
    board_upper = (exam_board or "").upper()
    if board_upper:
        pool_board = [
            q
            for q in pool
            if (q.get("board") or "").upper().startswith(board_upper[:3])
        ]
        if pool_board:
            pool = pool_board

    # 2) Filter by topics from UI (using simple keyword match on q["topic"])
    if req_topics:
        selected_lower = [t.lower() for t in req_topics]
        topic_keywords: List[str] = []
        for t in selected_lower:
            for label, kws in UI_TOPIC_KEYWORDS.items():
                if t == label.lower():
                    topic_keywords.extend(kws)
        if not topic_keywords:
            topic_keywords = selected_lower

        def matches_topic(q: Dict[str, Any]) -> bool:
            text = (q.get("topic") or "").lower()
            for kw in topic_keywords:
                if kw in text:
                    return True
            return False

        pool_topics = [q for q in pool if matches_topic(q)]
        if pool_topics:
            pool = pool_topics

    return pool


def _normalise_selected_topics(selected: List[str]) -> List[str]:
    """
    Old helper for stub generator – now only used if we fall back.
    """
    if not selected:
        return TOPIC_CODES
    result: List[str] = []
    for t in selected:
        if "." in t:
            result.append(t)
    return result or TOPIC_CODES


# =============================================================================
# API models
# =============================================================================

class PaperGenerateRequest(BaseModel):
    examBoard: str = Field(..., description="AQA | EDEXCEL | OCR")
    grade: str = Field(..., description="1–9 as string, e.g. '7'")
    numQuestions: int = Field(5, ge=1, le=60)
    selectedTopics: List[str] = []
    includeSolutions: bool = False


class PracticeRequest(BaseModel):
    topic: str
    count: int = Field(3, ge=1, le=20)


class CheckRequest(BaseModel):
    given: str
    expected: str


# =============================================================================
# Startup
# =============================================================================

@app.on_event("startup")
def _startup():
    # DB tables for /topics/list
    try:
        create_db_and_tables()
    except Exception as e:
        print("[WARN] create_db_and_tables failed:", e)
    os.makedirs(PAPERS_DIR, exist_ok=True)
    load_question_bank()


@app.get("/")
def root():
    return {"status": "ok", "service": "paper"}


@app.get("/health")
def health():
    return {"ok": True, "questions_loaded": len(QUESTION_BANK)}


# =============================================================================
# Paper generation
# =============================================================================

def _generate_paper_sync(req: PaperGenerateRequest) -> Dict[str, Any]:
    # First try to use the real question bank
    pool = _filter_bank_by_request(req.selectedTopics, req.examBoard)

    questions: List[Dict[str, Any]] = []

    if pool:
        # Sample with replacement if needed
        for _ in range(req.numQuestions):
            raw = random.choice(pool)
            qid = f"bank-{int(time.time() * 1000)}-{uuid.uuid4().hex[:6]}"
            questions.append(
                {
                    "qid": qid,
                    "topic": raw.get("topic", "unknown"),
                    "marks": raw.get("marks", 1),
                    "prompt": raw.get("prompt", ""),
                    "steps": raw.get("steps", []),
                    "final_answer": raw.get("final_answer", ""),
                }
            )
    else:
        # Fallback to stub generation
        topics = _normalise_selected_topics(req.selectedTopics)
        for i in range(req.numQuestions):
            questions.append(_stub_generate_question(topics[i % len(topics)], req.grade))

    paper_id = str(int(time.time() * 1000))
    paper = {
        "paper_id": paper_id,
        "meta": {
            "examBoard": req.examBoard,
            "grade": req.grade,
            "numQuestions": req.numQuestions,
            "selectedTopics": req.selectedTopics,
            "includeSolutions": req.includeSolutions,
            "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
        "questions": questions,
    }

    with open(os.path.join(PAPERS_DIR, f"{paper_id}.json"), "w", encoding="utf-8") as f:
        json.dump(paper, f, indent=2)

    return paper


# -------------------- synchronous -----------------------
@app.post("/paper/generate")
def paper_generate(req: PaperGenerateRequest):
    paper = _generate_paper_sync(req)
    # paper_id used by frontend to download PDF; preview lets you show questions on screen
    return {"paper_id": paper["paper_id"], "preview": paper}


# -------------------- async job flow (optional) --------
JOBS: Dict[str, Dict[str, Any]] = {}  # job_id -> {"status","paper_id","error"}


def _run_job(job_id: str, req_dict: Dict[str, Any]):
    try:
        paper = _generate_paper_sync(PaperGenerateRequest(**req_dict))
        JOBS[job_id] = {"status": "done", "paper_id": paper["paper_id"], "error": None}
    except Exception as e:
        JOBS[job_id] = {"status": "error", "paper_id": None, "error": str(e)}


@app.post("/paper/generate_async")
def paper_generate_async(req: PaperGenerateRequest, bg: BackgroundTasks):
    job_id = str(int(time.time() * 1000))
    JOBS[job_id] = {"status": "pending", "paper_id": None, "error": None}
    bg.add_task(_run_job, job_id, req.dict())
    return {"job_id": job_id, "status": "pending"}


@app.get("/paper/job/{job_id}")
def paper_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return job


# --------------------------- fetch paper + exports ----------------------------
@app.get("/paper/{paper_id}")
def get_paper(paper_id: str):
    path = os.path.join(PAPERS_DIR, f"{paper_id}.json")
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Paper not found")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _wrap_text(
    c: canvas.Canvas,
    text: str,
    max_w: float,
    x: float,
    y: float,
    leading: float = 12,
) -> float:
    words = text.split()
    line = ""
    while words:
        w = words[0]
        test = f"{line} {w}".strip()
        if stringWidth(test, c._fontname, c._fontsize) <= max_w:
            line = test
            words.pop(0)
        else:
            c.drawString(x, y, line)
            y -= leading
            line = ""
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def _draw_header(c: canvas.Canvas, meta: Dict[str, Any]):
    c.setFont("Helvetica-Bold", 14)
    c.drawString(
        20 * mm,
        280 * mm,
        f"{meta.get('examBoard', '-') } GCSE Mathematics Paper",
    )
    c.setFont("Helvetica", 10)
    c.drawString(
        20 * mm,
        274 * mm,
        f"Grade: {meta.get('grade','-')} | "
        f"Questions: {meta.get('numQuestions','-')} | "
        f"Solutions: {meta.get('includeSolutions', False)}",
    )
    c.setStrokeColor(colors.black)
    c.rect(10 * mm, 10 * mm, 190 * mm, 277 * mm, stroke=1, fill=0)


def _render_pdf(paper: Dict[str, Any]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, _ = A4
    _draw_header(c, paper["meta"])
    x_left, x_right = 20 * mm, width - 20 * mm
    text_w, y = x_right - x_left, 255 * mm
    c.setFont("Helvetica", 11)

    for idx, q in enumerate(paper["questions"], start=1):
        c.setFont("Helvetica-Bold", 11)
        c.drawString(x_left, y, f"{idx}.")
        c.setFont("Helvetica", 11)
        y = _wrap_text(c, q.get("prompt", ""), text_w - 15 * mm, x_left + 10 * mm, y)
        y -= 6
        c.setStrokeColor(colors.lightgrey)
        for _ in range(max(1, q.get("marks", 2)) * 2):
            c.line(x_left, y, x_right, y)
            y -= 8
            if y < 25 * mm:
                c.showPage()
                _draw_header(c, paper["meta"])
                c.setFont("Helvetica", 11)
                y = 255 * mm
        c.setStrokeColor(colors.black)
        c.setFont("Helvetica-Oblique", 9)
        c.drawRightString(
            x_right, y + 2, f"(Total {q.get('marks', 1)} mark(s))"
        )
        y -= 14
        if y < 30 * mm and idx < len(paper["questions"]):
            c.showPage()
            _draw_header(c, paper["meta"])
            c.setFont("Helvetica", 11)
            y = 255 * mm

    if paper["meta"].get("includeSolutions"):
        c.showPage()
        c.setFont("Helvetica-Bold", 14)
        c.drawString(20 * mm, 280 * mm, "Solutions")
        y = 265 * mm
        c.setFont("Helvetica", 11)
        for i, q in enumerate(paper["questions"], start=1):
            c.setFont("Helvetica-Bold", 11)
            c.drawString(20 * mm, y, f"Q{i}:")
            c.setFont("Helvetica", 11)
            y = _wrap_text(
                c,
                " → ".join(q.get("steps", [])) or "No steps provided.",
                170 * mm,
                30 * mm,
                y,
            )
            y = _wrap_text(
                c,
                f"Answer: {q.get('final_answer','')}",
                170 * mm,
                30 * mm,
                y,
            )
            y -= 10
            if y < 25 * mm and i < len(paper["questions"]):
                c.showPage()
                c.setFont("Helvetica-Bold", 14)
                c.drawString(20 * mm, 280 * mm, "Solutions (cont.)")
                c.setFont("Helvetica", 11)
                y = 265 * mm

    c.save()
    buf.seek(0)
    return buf.read()


@app.get("/paper/{paper_id}/pdf")
def paper_pdf(paper_id: str):
    path = os.path.join(PAPERS_DIR, f"{paper_id}.json")
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Paper not found")
    with open(path, "r", encoding="utf-8") as f:
        paper = json.load(f)
    pdf_bytes = _render_pdf(paper)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="paper_{paper_id}.pdf"'},
    )


@app.get("/paper/{paper_id}/txt")
def paper_txt(paper_id: str):
    path = os.path.join(PAPERS_DIR, f"{paper_id}.json")
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Paper not found")
    with open(path, "r", encoding="utf-8") as f:
        paper = json.load(f)
    meta = paper["meta"]
    lines = [
        f"{meta['examBoard']} GCSE Maths Paper {paper_id}",
        f"Grade: {meta['grade']} | Questions: {meta['numQuestions']} | "
        f"Solutions: {meta['includeSolutions']}",
        "",
    ]
    for i, q in enumerate(paper["questions"], start=1):
        lines.append(f"Q{i}. {q['prompt']} ({q.get('marks',1)} mark(s))\n")
    return PlainTextResponse("\n".join(lines))


# =============================================================================
# Small helper endpoints (topics/practice/check)
# =============================================================================

@app.get("/topics/list")
def topics_list() -> Dict[str, List[Dict[str, str]]]:
    # First try DB topics
    try:
        with Session(create_db_and_tables.__self__.engine) as s:  # type: ignore[attr-defined]
            rows = s.exec(select(Topic)).all()
            if rows:
                return {"topics": [{"key": t.key, "name": t.name} for t in rows]}
    except Exception:
        pass

    # Fallback: derive from QUESTION_BANK
    if QUESTION_BANK:
        seen: Dict[str, Dict[str, str]] = {}
        for q in QUESTION_BANK:
            key = q.get("topic") or "unknown"
            if key not in seen:
                seen[key] = {"key": key, "name": key}
        return {"topics": list(seen.values())}

    # Last resort: stub topics
    return {
        "topics": [
            {"key": k, "name": k.replace(".", " ").title()} for k in TOPIC_CODES
        ]
    }


@app.post("/practice/generate")
def practice_generate(req: PracticeRequest):
    # Use bank if possible
    if QUESTION_BANK:
        topic_lower = req.topic.lower()
        pool = [
            q
            for q in QUESTION_BANK
            if topic_lower in (q.get("topic") or "").lower()
        ]
        if not pool:
            pool = QUESTION_BANK
        items = []
        for _ in range(req.count):
            raw = random.choice(pool)
            qid = f"practice-{int(time.time() * 1000)}-{uuid.uuid4().hex[:6]}"
            items.append(
                {
                    "qid": qid,
                    "topic": raw.get("topic", "unknown"),
                    "marks": raw.get("marks", 1),
                    "prompt": raw.get("prompt", ""),
                    "steps": raw.get("steps", []),
                    "final_answer": raw.get("final_answer", ""),
                }
            )
        return {"items": items}

    # Fallback: stub one topic
    qs = [_stub_generate_question(req.topic, "5") for _ in range(req.count)]
    return {"items": qs}


@app.post("/check")
def check(req: CheckRequest):
    ok = req.given.strip().lower() == req.expected.strip().lower()
    return {"is_correct": ok}





    