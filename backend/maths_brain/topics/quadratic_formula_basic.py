# maths_brain/topics/quadratic_formula_basic.py
import random, math
from maths_brain.utils import compare_numbers

CODE = "algebra.quadratic.formula.basic"


def generate(seed=None):
    rnd = random.Random(seed or random.randrange(1_000_000))

    a = rnd.randint(1, 4)
    b = rnd.randint(-10, 10)
    c = rnd.randint(-10, 10)

    # Ensure real roots for this basic pack
    disc = b*b - 4*a*c
    tries = 0
    while disc < 0 and tries < 20:
        c = rnd.randint(-10, 10)
        disc = b*b - 4*a*c
        tries += 1

    display = f"Solve: {a}x^2 + {b}x + {c} = 0"
    payload = {"a": a, "b": b, "c": c, "seed": seed}

    steps = [
        "Write the formula: x = (-b ± √(b²-4ac)) / (2a).",
        f"Compute discriminant: b²-4ac = {b*b} - 4×{a}×{c} = {disc}.",
        "Substitute a,b,c into the formula and simplify."
    ]
    marks = 3
    return display, payload, steps, marks


def solve(payload):
    a, b, c = payload["a"], payload["b"], payload["c"]
    disc = b*b - 4*a*c
    if disc < 0:
        return []  # no real roots (shouldn't happen here)
    if disc == 0:
        return [-b / (2*a)]
    r = math.sqrt(disc)
    roots = [(-b + r)/(2*a), (-b - r)/(2*a)]
    # Return numeric roots (floats)
    return roots


def _split_user_roots(user):
    """Accept 'r1,r2', 'r1 r2', or list/tuple."""
    if isinstance(user, (list, tuple)):
        return [str(x) for x in user]
    s = str(user).strip()
    for sep in [",", ";"]:
        s = s.replace(sep, " ")
    parts = [p for p in s.split() if p]
    return parts


def accept(expected, user_answer, tol=1e-2):
    """Order-insensitive root check with numeric tolerance."""
    if not expected:
        return str(user_answer).strip().lower() in {"no real roots", "no solution", "none"}
    parts = _split_user_roots(user_answer)
    if len(parts) < len(expected):
        return False
    matched = [any(compare_numbers(e, p, tol) for p in parts) for e in expected]
    return all(matched)


def hints(payload):
    a, b, c = payload["a"], payload["b"], payload["c"]
    return [
        f"Step 1: Identify a={a}, b={b}, c={c} from ax²+bx+c=0.",
        "Step 2: Recall x = (-b ± √(b²-4ac)) / (2a).",
        f"Step 3: Work out b²−4ac = ({b})² − 4×{a}×{c}.",
        "Step 4: If >0 expect two roots; =0 one root; <0 no real roots.",
        "Step 5: Substitute and simplify carefully (mind the −b and divide by 2a)."
    ]


def common_mistakes(payload):
    return [
        "Forgetting the ± (only giving one root).",
        "Sign error on −b (e.g. −(−3) = −3 instead of +3).",
        "Arithmetic mistake computing b² − 4ac.",
        "Forgetting to divide the entire numerator by 2a.",
    ]

