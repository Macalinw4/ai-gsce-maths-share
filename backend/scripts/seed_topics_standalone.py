# backend/scripts/seed_topics_standalone.py
# Standalone seeder that avoids importing your full models.py
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine, Session, select

# --- define only the Topic table we need ---
class Topic(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    key: str = Field(index=True, unique=True)
    name: str
    is_active: bool = True

SEED = [
    ("number.percent_of_amount", "Percent of an amount"),
    ("algebra.linear.twostep", "Two-step linear equations"),
    ("geometry.pythagoras.hyp", "Pythagoras (find hypotenuse)"),
    ("stats.mean.small", "Mean of small data sets"),
]

def main():
    # Use the same DB file as your app (adjust path if yours is different)
    engine = create_engine("sqlite:///app.db")  # relative to backend/

    # Create ONLY the Topic table if missing
    SQLModel.metadata.create_all(engine, tables=[Topic.__table__])

    with Session(engine) as s:
        existing = {t.key for t in s.exec(select(Topic)).all()}
        added = 0
        for key, name in SEED:
            if key not in existing:
                s.add(Topic(key=key, name=name))
                added += 1
        s.commit()

    print(f"✅ Seed complete: {added} new topic(s) added")

if __name__ == "__main__":
    main()
