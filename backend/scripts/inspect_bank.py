# scripts/inspect_bank.py
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def inspect_bank(bank_dir: Path) -> None:
    if not bank_dir.exists():
        print(f"❌ Bank path not found: {bank_dir}")
        return

    files = list(bank_dir.rglob("*.json"))
    print(f"🔍 Found {len(files)} question records in {bank_dir}.")

    by_board = Counter()
    missing_board = 0
    topics = Counter()

    for fp in files:
        try:
            with fp.open("r", encoding="utf-8") as f:
                obj = json.load(f)
        except Exception:
            # skip unreadable/bad JSON
            continue

        board = (obj.get("board") or "UNKNOWN").strip()
        by_board[board] += 1
        if board == "UNKNOWN":
            missing_board += 1

        topic = obj.get("topic")
        if topic:
            topics[topic] += 1

    print(f"• Missing 'board': {missing_board}")
    print(f"• By board: {dict(by_board)}")

    top10 = topics.most_common(10)
    print(f"• Top topics (10): {top10}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bank", default="data/papers", help="folder containing JSON questions (recurses)")
    args = parser.parse_args()
    inspect_bank(Path(args.bank))

if __name__ == "__main__":
    main()
