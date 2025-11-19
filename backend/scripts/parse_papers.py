import os
import re
import json
import argparse
from pathlib import Path
import fitz  # PyMuPDF

# -------------------------------
# Argument setup
# -------------------------------
ap = argparse.ArgumentParser(description="Parse GCSE exam PDFs into question JSONs.")
ap.add_argument("--root", required=True, help="Root folder containing exam PDFs.")
ap.add_argument("--out", default="data/papers", help="Output directory for parsed JSON files.")
ap.add_argument("--board", choices=["AQA", "Edexcel", "OCR"], help="Force exam board tag on output.")
args = ap.parse_args()

# -------------------------------
# Helper functions
# -------------------------------
def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extracts text from a PDF file using PyMuPDF."""
    text = ""
    try:
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
    except Exception as e:
        print(f"⚠️ Failed to extract {pdf_path.name}: {e}")
    return text


def split_questions(text: str):
    """Roughly splits text into individual question sections."""
    # Basic split pattern for question numbers like "1.", "2)", etc.
    parts = re.split(r"\n\s*(?:Q\s*)?(\d{1,2})[\.\)]\s+", text)
    questions = []
    for i in range(1, len(parts), 2):
        qnum = parts[i]
        qbody = parts[i + 1] if i + 1 < len(parts) else ""
        if qbody.strip():
            questions.append((qnum, qbody.strip()))
    return questions


def detect_topic(text: str) -> str:
    """Detects topic name heuristically."""
    text_lower = text.lower()
    if "pythagoras" in text_lower:
        return "geometry.pythagoras.hyp"
    elif "percent" in text_lower:
        return "number.percent_of_amount"
    elif "mean" in text_lower:
        return "stats.mean.small"
    elif "equation" in text_lower:
        return "algebra.linear.twostep"
    elif "factorise" in text_lower:
        return "algebra.quadratics.factorise"
    elif "expand" in text_lower:
        return "algebra.expand.double"
    else:
        return "unknown.topic"


def detect_grade(text: str) -> str:
    """Very rough estimate of grade difficulty."""
    if any(word in text for word in ["prove", "show that", "hence", "simultaneous"]):
        return "8-9"
    elif any(word in text for word in ["fraction", "simplify", "expand"]):
        return "4-6"
    else:
        return "1-3"


# -------------------------------
# Main parse loop
# -------------------------------
root = Path(args.root)
out_dir = Path(args.out)
out_dir.mkdir(parents=True, exist_ok=True)

pdf_files = list(root.glob("*.pdf"))
if not pdf_files:
    print(f"⚠️ No PDFs found in {root}")
    exit()

print(f"📂 Scanning: {root}")
print(f"📦 Output: {out_dir}")
print(f"🧩 Board tag: {args.board or 'UNKNOWN'}")

total_q = 0
for pdf_path in pdf_files:
    text = extract_text_from_pdf(pdf_path)
    questions = split_questions(text)
    board = args.board or "UNKNOWN"

    # For each question
    for idx, (qnum, qtext) in enumerate(questions, start=1):
        qid = f"{hash(pdf_path.name + qnum + board) & 0xFFFFFFFF}"
        record = {
            "id": qid,
            "paper": pdf_path.name,
            "question_number": qnum,
            "prompt": qtext,
            "topic": detect_topic(qtext),
            "grade": detect_grade(qtext),
            "board": board,  # <— main fix
        }

        out_path = out_dir / f"{qid}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

        total_q += 1

print(f"✅ Done: {total_q} questions written to {out_dir}")

