# backend/scripts/seed_all_local.py
from sqlmodel import Session, select
from database import engine
from models import Topic, Question, QuestionUse
import json

TOPICS = {
    "number.fractions": "Fractions & Decimals",
    "number.percentages": "Percentages",
    "ratio.proportion": "Ratio & Proportion",
    "algebra.linear": "Linear Equations",
    "algebra.expand": "Expanding & Factorising",
    "algebra.quadratic": "Quadratics",
    "algebra.indices": "Indices & Surds",
    "geometry.area": "Area & Perimeter",
    "geometry.pythagoras": "Pythagoras",
    "geometry.trig": "Right-angle Trigonometry",
    "probability.basic": "Basic Probability",
    "statistics.averages": "Averages & Range",
    "sequences": "Sequences (nth term)",
    "graphs_linear": "Linear Graphs",
}

BANK = [
    # (topic_key, difficulty, prompt, meta)
    ("number.fractions", 2, "Simplify 18/24.", {"answer_exact":"3/4","marks":1}),
    ("number.fractions", 2, "Write 0.375 as a fraction in simplest form.", {"answer_exact":"3/8","marks":2}),
    ("number.fractions", 2, "Work out 6.3 × 2.4.", {"answer_decimal":15.12,"marks":2}),
    ("number.percentages", 2, "Increase £480 by 12%.", {"answer_decimal":537.6,"marks":2}),
    ("number.percentages", 3, "£x is decreased by 20% to 84. Find x.", {"answer_decimal":105.0,"marks":3}),
    ("ratio.proportion", 2, "Simplify the ratio 12:18.", {"answer_exact":"2:3","marks":1}),
    ("ratio.proportion", 3, "£72 is shared in ratio 5:3. Smaller share?", {"answer_decimal":27.0,"marks":2}),
    ("algebra.linear", 2, "Solve 3x+5=20.", {"answer_exact":"5","marks":2}),
    ("algebra.linear", 3, "Solve 2(x−3)=5−x.", {"answer_exact":"11/3","marks":3}),
    ("algebra.expand", 3, "Factorise x^2−5x+6.", {"answer_exact":"(x-2)(x-3)","marks":2}),
    ("algebra.expand", 4, "Factorise 3x^2−12x.", {"answer_exact":"3x(x-4)","marks":1}),
    ("algebra.quadratic", 3, "Solve x^2−7x+10=0.", {"answer_exact":"{2,5}","marks":3}),
    ("algebra.indices", 3, "Simplify a^3 × a^5.", {"answer_exact":"a^8","marks":1}),
    ("algebra.indices", 3, "Simplify √50.", {"answer_exact":"5√2","marks":2}),
    ("geometry.area", 2, "Rectangle 8 cm by 5 cm. Area (cm^2)?", {"answer_decimal":40.0,"marks":1}),
    ("geometry.area", 3, "Circle radius 7 cm. Give the exact area.", {"answer_exact":"49π","marks":2}),
    ("geometry.pythagoras", 3, "Right triangle legs 6 and 8 cm. Hypotenuse?", {"answer_decimal":10.0,"marks":2}),
    ("geometry.trig", 3, "Opposite=9, hypotenuse=15. Find sinθ.", {"answer_decimal":0.6,"marks":2}),
    ("probability.basic", 2, "Roll a fair die. P(odd)?", {"answer_exact":"1/2","marks":1}),
    ("statistics.averages", 2, "Data: 3,5,6,6,8. Median?", {"answer_decimal":6.0,"marks":1}),
    ("sequences", 3, "nth term of 5,8,11,14,…", {"answer_exact":"3n+2","marks":2}),
    ("graphs_linear", 2, "Gradient through (1,3) and (5,11).", {"answer_decimal":2.0,"marks":2}),
]

def ensure_topics(db):
    ids = {}
    for k, name in TOPICS.items():
        t = db.exec(select(Topic).where(Topic.key == k)).one_or_none()
        if not t:
            t = Topic(key=k, name=name, is_active=True)
            db.add(t); db.commit(); db.refresh(t)
        ids[k] = t.id
    return ids

def insert_bank(db, board: str, use: str, tmap):
    cnt = 0
    for (tkey, diff, prompt, meta) in BANK:
        meta = dict(meta)
        meta["topic"] = tkey
        meta["grade_band"] = "1-3"
        q = Question(
            topic_id=tmap[tkey],
            prompt=prompt,
            difficulty=diff,
            meta_json=json.dumps(meta),
            board=board,
            use=use,                   # "paper" or "topic" or QuestionUse.both
            source_filename=f"{board}_seed_local"
        )
        db.add(q); cnt += 1
    db.commit()
    return cnt

def run():
    with Session(engine) as db:
        tmap = ensure_topics(db)
        total = 0
        # Seed 30 per board fast: 15 paper + 15 topic (same bank tagged differently)
        for board in ["AQA","OCR","Edexcel"]:
            total += insert_bank(db, board, "paper", tmap)
            total += insert_bank(db, board, "topic", tmap)
            print(f"[+] Seeded {board}: 2×{len(BANK)} = {2*len(BANK)}")
        print(f"[✓] Done. Inserted ~{total} questions across 3 boards.")

if __name__ == "__main__":
    run()
