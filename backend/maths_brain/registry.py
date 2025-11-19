from maths_brain.number import percent_of_amount
from maths_brain.algebra import linear_two_step

REGISTRY = {
    "number.percent_of_amount": percent_of_amount.generate,
    "algebra.linear.twostep": linear_two_step.generate,
    # add more topics as you implement them
}

def generate_question_for_topic(code: str, grade: int):
    fn = REGISTRY.get(code)
    if not fn:
        raise ValueError(f"Unknown topic: {code}")
    return fn(int(grade))
