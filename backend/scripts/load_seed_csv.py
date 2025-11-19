import csv, json, os
from sqlmodel import Session, select
from database import engine
from models import Topic, Question

CSV_PATH = os.getenv("SEED_CSV", "data/questions_seed.csv")

def get_or_create_topic(db: Session, key: str) -> Topic:
    t = db.exec(select(Topic).where(Topic.key==key)).one_or_none()
    if t: return t
    t = Topic(key=key, name=key.replace("_"," ").title())
    db.add(t); db.commit(); db.refresh(t); return t

def run():
    with Session(engine) as db, open(CSV_PATH, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        rows = list(r)
        for row in rows:
            topic = get_or_create_topic(db, row["topic_key"].strip())
            meta = {
                "board": row["board"].strip(),
                "tier": row["tier"].strip(),
                "paper_label": row["paper_label"].strip(),
                "marks": int(row["marks"]) if row["marks"] else None,
                "source": row["source"].strip(),
                "answer_exact": row["answer_exact"].strip() if row["answer_exact"] else None,
                "answer_decimal": float(row["answer_decimal"]) if row["answer_decimal"] else None,
            }
            q = Question(
                topic_id=topic.id,
                prompt=row["prompt"].strip(),
                difficulty=int(row["difficulty"]) if row["difficulty"] else None,
                meta_json=json.dumps(meta),
            )
            db.add(q)
        db.commit()
    print(f"Loaded {len(rows)} questions from {CSV_PATH}")

if __name__ == "__main__":
    run()
