# scripts/seed_aqa.py
from sqlmodel import Session, select
from database import engine
from models import Topic, Question
import json

TOPICS = [
    ("number_fractions", "Fractions & Decimals"),
    ("number_percentages", "Percentages"),
    ("algebra_equations", "Linear Equations"),
    ("algebra_factorising", "Factorising"),
    ("algebra_indices_surds", "Indices & Surds"),
    ("ratio_proportion", "Ratio & Proportion"),
    ("geometry_shapes", "Area & Perimeter"),
    ("geometry_pythagoras", "Pythagoras"),
    ("geometry_angles", "Angles"),
    ("probability_basic", "Basic Probability"),
    ("statistics_averages", "Averages & Range"),
    ("sequences", "Sequences (nth term)"),
]

QUESTIONS = [
    # Fractions / Decimals
    ("number_fractions", 2, "Simplify \\( \\frac{18}{24} \\).", {"answer_exact": "3/4", "marks": 1, "source": "AQA style H P1"}),
    ("number_fractions", 2, "Work out \\(6.3\\times2.4\\) without a calculator.", {"answer_decimal": 15.12, "marks": 2, "source": "AQA style H P1"}),
    ("number_fractions", 3, "Write \\(0.375\\) as a fraction in simplest form.", {"answer_exact": "3/8", "marks": 2, "source": "AQA style H P1"}),

    # Percentages
    ("number_percentages", 2, "Increase £480 by 12%.", {"answer_decimal": 537.6, "marks": 2, "source": "AQA style H P1"}),
    ("number_percentages", 3, "£x is decreased by 20% to give 84. Find x.", {"answer_decimal": 105.0, "marks": 3, "source": "AQA style H P1"}),

    # Linear Equations
    ("algebra_equations", 2, "Solve \\(3x+5=20\\).", {"answer_exact": "5", "marks": 2, "source": "AQA style H P1"}),
    ("algebra_equations", 3, "Solve \\(2( x-3 )=5- x\\).", {"answer_exact": "11/3", "marks": 3, "source": "AQA style H P1"}),

    # Factorising
    ("algebra_factorising", 3, "Factorise \\(x^2-5x+6\\).", {"answer_exact": "(x-2)(x-3)", "marks": 2, "source": "AQA style H P1"}),
    ("algebra_factorising", 4, "Solve \\(x^2-7x+10=0\\).", {"answer_exact": "{2,5}", "marks": 3, "source": "AQA style H P1"}),

    # Indices & Surds
    ("algebra_indices_surds", 3, "Simplify \\(a^3\\times a^5\\).", {"answer_exact": "a^8", "marks": 1, "source": "AQA style H P1"}),
    ("algebra_indices_surds", 3, "Simplify \\(\\sqrt{50}\\).", {"answer_exact": "5\\sqrt{2}", "marks": 2, "source": "AQA style H P1"}),

    # Ratio & Proportion
    ("ratio_proportion", 2, "Simplify the ratio 12:18.", {"answer_exact": "2:3", "marks": 1, "source": "AQA style H P1"}),
    ("ratio_proportion", 3, "£72 is shared in the ratio 5:3. How much is the smaller share?", {"answer_decimal": 27.0, "marks": 2, "source": "AQA style H P1"}),

    # Geometry: area/perimeter
    ("geometry_shapes", 2, "A rectangle is 8 cm by 5 cm. Find its area.", {"answer_decimal": 40.0, "marks": 1, "source": "AQA style H P1"}),
    ("geometry_shapes", 3, "A circle has radius 7 cm. Give the exact area.", {"answer_exact": "49\\pi", "marks": 2, "source": "AQA style H P1"}),

    # Pythagoras
    ("geometry_pythagoras", 3, "Right triangle with legs 6 cm and 8 cm. Find hypotenuse.", {"answer_decimal": 10.0, "marks": 2, "source": "AQA style H P1"}),

    # Angles
    ("geometry_angles", 2, "Angles on a straight line are x and (3x+20). Find x.", {"answer_decimal": 40.0, "marks": 2, "source": "AQA style H P1"}),

    # Probability
    ("probability_basic", 2, "A fair six-sided die is rolled. P(odd number)?", {"answer_exact": "1/2", "marks": 1, "source": "AQA style H P1"}),

    # Statistics
    ("statistics_averages", 2, "Numbers: 3, 5, 6, 6, 8. Find the median.", {"answer_decimal": 6.0, "marks": 1, "source": "AQA style H P1"}),
    ("statistics_averages", 3, "Numbers: 4, 7, 9, 10. Find the mean.", {"answer_decimal": 7.5, "marks": 2, "source": "AQA style H P1"}),

    # Sequences
    ("sequences", 3, "Find the nth term of 5, 8, 11, 14, ...", {"answer_exact": "3n+2", "marks": 2, "source": "AQA style H P1"}),
]

def get_or_create_topic(db: Session, key: str, name: str) -> Topic:
    t = db.exec(select(Topic).where(Topic.key == key)).one_or_none()
    if t:
        return t
    t = Topic(key=key, name=name, is_active=True)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def run():
    with Session(engine) as db:
        # topics
        tmap = {}
        for key, name in TOPICS:
            tmap[key] = get_or_create_topic(db, key, name)

        # questions (AQA-only)
        for key, diff, prompt, meta in QUESTIONS:
            q = Question(
                topic_id=tmap[key].id,
                prompt=prompt,
                difficulty=diff,
                meta_json=json.dumps(meta),
                board="AQA",  # important
            )
            db.add(q)

        db.commit()
        print("Seeded AQA topics + 20 questions.")

if __name__ == "__main__":
    run()
