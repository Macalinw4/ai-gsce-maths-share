# scripts/inspect_bank.py
from __future__ import annotations
import json, re
from pathlib import Path
from collections import Counter

ROOT = Path("data/papers")

def iter_records():
    for jf in ROOT.glob("*.json"):
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        # Support two shapes:
        #  (A) {"meta": {...}, "questions":[ {...}, ... ]}
        #  (B) [ {...}, {...} ]
        if isinstance(data, dict) and isinstance(data.get("questions"), list):
            recs = data["questions"]
        elif isinstance(data, list):
            recs = data
        else:
            continue

        for r in recs:
            if not isinstance(r, dict):
                continue
            yield jf.name, r

def main():
    total = 0
    missing_board = 0
    board_ct = Counter()
    topic_ct = Counter()

    for fname, r in iter_records():
        total += 1
        board = (r.get("board") or "").strip()
        if not board:
            missing_board += 1

        # light normalisation for quick dashboard
        board_norm = board.upper().replace("EDEXCEL", "Edexcel").replace("AQA", "AQA").replace("OCR", "OCR")
        if board_norm in {"AQA", "Edexcel", "OCR"}:
            board_ct[board_norm] += 1
        else:
            board_ct["UNKNOWN"] += 1

        topic_key = r.get("topic") or r.get("topic_key") or r.get("topicKey") or ""
        topic_ct[topic_key] += 1

    print(f"🔍 Found {total} question records in {ROOT}.")
    print(f"• Missing 'board': {missing_board}")
    print("• By board:", dict(board_ct))
    top_topics = topic_ct.most_common(10)
    print("• Top topics (10):", top_topics)

if __name__ == "__main__":
    main()
