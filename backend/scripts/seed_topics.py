# scripts/seed_topics.py
from database import create_db_and_tables, engine
from sqlmodel import Session, select
from models import Topic

SEED = [
    ("number.percent_of_amount", "Percent of an amount"),
    ("algebra.linear.twostep", "Two-step linear equations"),
    ("geometry.pythagoras.hyp", "Pythagoras (find hypotenuse)"),
    ("stats.mean.small", "Mean of small data sets"),
]

def main():
    # make sure tables exist
    create_db_and_tables()

    with Session(engine) as s:
        existing = {t.key for t in s.exec(select(Topic)).all()}
        added = 0
        for key, name in SEED:
            if key not in existing:
                s.add(Topic(key=key, name=name))
                added += 1
        s.commit()
    print(f"✅ seed complete: {added} new topic(s) added")

if __name__ == "__main__":
    main()

