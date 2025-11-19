# maths_brain/topics/simultaneous_linear_basic.py
import random
from maths_brain.utils import compare_numbers

CODE = "algebra.simultaneous.linear.basic"


def generate(seed=None):
    rnd = random.Random(seed or random.randrange(1_000_000))

    # Build a non-singular 2x2 system
    while True:
        a, b, d, e = [rnd.randint(1, 6) for _ in range(4)]
        c, f = rnd.randint(3, 20), rnd.randint(3, 20)
        det = a*e - b*d
        if det != 0:
            break

    display = f"Solve simultaneously: {a}x + {b}y = {c}, {d}x + {e}y = {f}"
    payload = {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f, "seed": seed}

    steps = [
        "Write equations in standard form.",
        "Eliminate one variable (multiply equations if needed).",
        "Solve for the remaining variable.",
        "Substitute back to find the other variable."
    ]
    marks = 4
    return display, payload, steps, marks


def solve(payload):
    a, b, c, d, e, f = payload["a"], payload["b"], payload["c"], payload["d"], payload["e"], payload["f"]
    det = a*e - b*d
    x = (c*e - b*f) / det
    y = (a*f - c*d) / det
    return (x, y)  # floats


def _split_pair(user):
    if isinstance(user, (list, tuple)) and len(user) == 2:
        return [str(user[0]), str(user[1])]
    s = str(user).strip()
    for sep in [",", ";"]:
        s = s.replace(sep, " ")
    parts = [p for p in s.split() if p]
    return parts if len(parts) == 2 else None


def accept(expected, user_answer, tol=1e-2):
    """Accept (x,y) as tuple/list or 'x,y' string; tolerant numeric compare."""
    parts = _split_pair(user_answer)
    if not parts:
        return False
    return compare_numbers(expected[0], parts[0], tol) and compare_numbers(expected[1], parts[1], tol)


def hints(payload):
    return [
        "Choose a variable to eliminate by matching coefficients (you may need to multiply one or both equations).",
        "Add or subtract the equations to eliminate that variable.",
        "Solve the resulting single-variable equation.",
        "Substitute back into one of the originals to find the second variable.",
    ]


def common_mistakes(payload):
    return [
        "Not multiplying BOTH sides when scaling an equation.",
        "Sign error when adding/subtracting equations during elimination.",
        "Arithmetic slips when substituting back to find the second value.",
    ]

