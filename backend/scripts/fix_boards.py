# scripts/fix_boards.py
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from typing import Dict, Any, List, Tuple

AQA_PAT = re.compile(r"\bAQA\b|(^|[^A-Za-z0-9])8300([^A-Za-z0-9]|$)", re.I)
EDEXCEL_PAT = re.compile(r"\bEDEXCEL\b|\bPEARSON\b|\b1MA1\b", re.I)
OCR_PAT = re.compile(r"\bOCR\b|\bJ560\b|\bJ567\b|\bJxxx\b", re.I)

def guess_board_from_text(text: str) -> str | None:
    if not text:
        return None
    if AQA_PAT.search(text):
        return "AQA"
    if EDEXCEL_PAT.search(text):
        return "Edexcel"
    if OCR_PAT.search(text):
        return "OCR"
    return None

def guess_board_from_path(p: Path) -> str | None:
    parts = [s.lower() for s in p.parts]
    if any("aqa" in s for s in parts): return "AQA"
    if any("edexcel" in s for s in parts): return "Edexcel"
    if any(s == "ocr" or "ocr-" in s or "ocr_" in s for s in parts): return "OCR"
    # filename hints
    name = p.name
    return guess_board_from_text(name)

def safe_load(path: Path) -> Dict[str, Any] | List[Dict[str, Any]] | None:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def iter_question_dicts(payload: Any) -> List[Dict[str, Any]]:
    """
    Supports two shapes:
      1) {'questions': [ {...}, {...} ], 'meta': {...}}
      2) A list of question dicts directly: [ {...}, {...} ]
    """
    if isinstance(payload, dict) and isinstance(payload.get("questions"), list):
        return payload["questions"]
    if isinstance(payload, list) and all(isinstance(x, dict) for x in payload):
        return payload
    return []

def extract_source_str(payload: Any) -> str:
    # Try common fields that might contain filename or path
    if isinstance(payload, dict):
        meta = payload.get("meta") or {}
        cand = meta.get("source") or meta.get("paper_name") or meta.get("src") or meta.get("source_path")
        if isinstance(cand, str): return cand
    return ""

def main():
    ap = argparse.ArgumentParser(description="Retro-tag 'board' into question JSONs.")
    ap.add_argument("--bank", default="data/papers", help="Folder containing .json question banks")
    ap.add_argument("--dry-run", action="store_true", help="Don’t write files; just report")
    ap.add_argument("--default-board", choices=["AQA","Edexcel","OCR"], default=None,
                    help="If still unknown after guessing, force this board")
    args = ap.parse_args()

    bank = Path(args.bank).resolve()
    if not bank.exists():
        print(f"❌ Bank path not found: {bank}")
        return

    paths = sorted(bank.rglob("*.json"))
    if not paths:
        print(f"❌ No JSON files under {bank}")
        return
    print(f"🔎 Scanning {len(paths)} JSON files under {bank}")

    total_q = 0
    set_now = 0
    already = 0
    unknown = 0
    by_board = {"AQA":0, "Edexcel":0, "OCR":0, "UNKNOWN":0}

    for path in paths:
        payload = safe_load(path)
        if payload is None:
            continue

        # Paths & internal strings for guessing
        board_from_path = guess_board_from_path(path)
        board_from_internal = guess_board_from_text(extract_source_str(payload))

        questions = iter_question_dicts(payload)
        if not questions:
            continue

        file_changed = False
        for q in questions:
            total_q += 1
            b = q.get("board")
            if b in {"AQA","Edexcel","OCR"}:
                already += 1
                by_board[b] = by_board.get(b,0)+1
                continue

            # Guess priority: internal -> path -> default
            guessed = board_from_internal or board_from_path
            if not guessed and args.default_board:
                guessed = args.default_board

            if guessed:
                q["board"] = guessed
                by_board[guessed] = by_board.get(guessed,0)+1
                set_now += 1
                file_changed = True
            else:
                unknown += 1
                by_board["UNKNOWN"] = by_board.get("UNKNOWN",0)+1

        if file_changed and not args.dry_run:
            try:
                with path.open("w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"⚠️ Failed to write {path}: {e}")

    print("\n✅ Finished.")
    print(f"• Questions total: {total_q}")
    print(f"• Already tagged: {already}")
    print(f"• Newly tagged  : {set_now}")
    print(f"• Still UNKNOWN : {unknown}")
    print(f"• By board      : {by_board}")

if __name__ == "__main__":
    main()
