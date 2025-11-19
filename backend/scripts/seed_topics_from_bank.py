# scripts/seed_topics_from_bank.py
from pathlib import Path
import json
from sqlmodel import Session, select
from database import engine  # uses your existing engine
from models import Topic

BANK_ROOT = Path("data/papers")

def iter_json_files(root: Path):
    for p in root.rglob("*.json"):
        # skip non-question-bank JSONs if any
        if p.name.lower().endswith(".json"):
            yield p

def collect_topics(root: Path) -> set[str]:
    keys = set()
    for jf in iter_json_files(root):
        try:
            with jf.open("r", encoding="utf-8") as f:
                data = json.load(f)
            # each file: either a single question dict or {"questions":[...]}
            items = data.get("questions") if isinstance(data, dict) and "questions" in data else data
            if isinstance(items, dict):  # single-question dict mis-saved
                items = [items]
            if not isinstance(items, list):
                continue
            for q in items:
                t = q.get("topic") or q.get("topic_key") or q.get("normalized_topic") or "unknown.topic"
                if isinstance(t, str):
                    keys.add(t.strip())
        except Exception:
            pass
    return keys

def main():
    topics = collect_topics(BANK_ROOT)
    print(f"Found {len(topics)} unique topics in {BANK_ROOT}")

    with Session(engine) as s:
        existing = {t.key for t in s.exec(select(Topic)).all()}
        new = sorted(k for k in topics if k and k not in existing)
        for k in new:
            s.add(Topic(key=k, name=k.replace('.', ' ').title()))
        s.commit()
        print(f"Inserted {len(new)} new topics. Total now: {len(existing) + len(new)}")

if __name__ == "__main__":
    main()
