from dataclasses import dataclass
from maths_brain.difficulty import band_for_grade
import random

@dataclass
class Q:
    display: str; final_answer: str; steps: list[str]; marks: int
    meta: dict; template_id: str; params: dict

def pick_percent(grade: int) -> int:
    if grade <= 4:  return random.choice([5,10,20,25,50])
    if grade <= 6:  return random.choice([10,15,20,25,30,33,40,50,60])
    return random.choice([12,17,22,35,37,62,73])

def generate(grade: int) -> Q:
    B = band_for_grade(grade)
    p = pick_percent(grade)
    base = random.choice([40,60,80,100,120,150,200,240,300])
    value = base * (p/100)
    is_int = abs(value - round(value)) < 1e-9

    disp = f"Find {p}% of £{base}."
    if is_int:
        steps = [f"{p}% = {p/100}", f"£{base} × {p/100} = £{int(value)}"]
        ans = f"£{int(value)}"; marks = 2 if grade <= 4 else 3
    else:
        steps = [f"{p}% = {p/100}", f"£{base} × {p/100} = £{value:.2f}"]
        ans = f"£{value:.2f}"; marks = 3 if grade <= 6 else 4

    return Q(disp, ans, steps, marks,
             {"topic":"number.percent_of_amount","grade":grade},
             "pct#p_of_amount", {"p":p,"base":base})
