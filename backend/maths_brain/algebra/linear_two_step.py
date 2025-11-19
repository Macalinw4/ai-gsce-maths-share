from dataclasses import dataclass
from maths_brain.difficulty import band_for_grade, pick_int

@dataclass
class Q:
    display: str; final_answer: str; steps: list[str]; marks: int
    meta: dict; template_id: str; params: dict

def generate(grade: int) -> Q:
    B = band_for_grade(grade)
    # Easy: ax + b = c
    if not B.multi_step:
        a = pick_int(B.n_small, allow_neg=False, exclude_zero=True)
        x = pick_int(B.n_small, allow_neg=B.allow_neg)
        b = pick_int(B.n_med,  allow_neg=B.allow_neg)
        c = a*x + b
        disp = f"Solve {a}x + {b} = {c}."
        steps = [f"{a}x = {c} - {b}", f"x = {(c-b)}/{a}", f"x = {x}"]
        marks = 2 if grade <= 3 else 3
        return Q(disp, str(x), steps, marks,
                 {"topic":"algebra.linear.twostep","grade":grade},
                 "lin2#ax+b=c", {"a":a,"b":b,"c":c})
    # Harder: ax + b = cx + d
    a = pick_int(B.n_small, allow_neg=True,  exclude_zero=True)
    c = pick_int(B.n_small, allow_neg=True,  exclude_zero=True)
    while a == c:
        c = pick_int(B.n_small, allow_neg=True, exclude_zero=True)
    x = pick_int(B.n_small, allow_neg=B.allow_neg)
    b = pick_int(B.n_med,  allow_neg=B.allow_neg)
    d = a*x + b - c*x
    disp = f"Solve {a}x + {b} = {c}x + {d}."
    steps = [f"{a}x - {c}x = {d} - {b}", f"{a-c}x = {d-b}", f"x = {(d-b)}/{(a-c)} = {x}"]
    marks = 3 if grade <= 6 else 4
    return Q(disp, str(x), steps, marks,
             {"topic":"algebra.linear.twostep","grade":grade},
             "lin2#ax+b=cx+d", {"a":a,"b":b,"c":c,"d":d})
