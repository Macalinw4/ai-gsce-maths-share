# scripts/patch_boards_from_filename.py
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path("data/papers")
PATTERNS = [
    (re.compile(r"aqa", re.I), "AQA"),
    (re.compile(r"edexcel|ede?x", re.I), "Edexcel"),
    (re.compile(r"\bocr\b", re.I), "OCR"),
]

def infer_board_from_name(name: str) -> str | None:
    for rx, board in PATTERNS:
        if rx.search(name):
            return board
    return None

def main():
    patched_files = 0
    patched_records = 0

    for jf in ROOT.glob("*.json"):
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue

        board_guess = infer_board_from_name(jf.name)
        changed = False

        # shape A: paper dict with "questions"
        if isinstance(data, dict) and isinstance(data.get("questions"), list):
            for r in data["questions"]:
                if isinstance(r, dict) and not r.get("board") and board_guess:
                    r["board"] = board_guess
                    changed = True
                    patched_records += 1

        # shape B: list of question dicts
        elif isinstance(data, list):
            for r in data:
                if isinstance(r, dict) and not r.get("board") and board_guess:
                    r["board"] = board_guess
                    changed = True
                    patched_records += 1

        if changed:
            jf.write_text(json.dumps(data, indent=2), encoding="utf-8")
            patched_files += 1
            print(f"✅ Patched {jf.name} -> board={board_guess}")

    print(f"🎯 Done. Files patched: {patched_files}, records patched: {patched_records}")

if __name__ == "__main__":
    main()
