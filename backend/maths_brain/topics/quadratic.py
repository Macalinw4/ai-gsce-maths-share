import random
import math
from maths_brain.utils import compare_numbers

CODE = "algebra.quadratic"

def generate():
    # ax^2 + bx + c = 0
    a = random.randint(1, 5)
    b = random.randint(-10, 10)
    c = random.randint(-10, 10)

    display = f"Solve: {a}x² + {b}x + {c} = 0"
    payload = {"a": a, "b": b, "c": c, "topic": CODE}

    disc = b**2 - 4*a*c
    if disc < 0:
        steps = [
            "Find discriminant b² - 4ac < 0.",
            "No real roots."
        ]
        marks = 2
    elif disc == 0:
        steps = [
            "Compute discriminant b² - 4ac = 0.",
            "Single root: -b / (2a)."
        ]
        marks = 2
    else:
        steps = [
            "Compute discriminant b² - 4ac > 0.",
            "Two roots: (-b ± √disc) / (2a)."
        ]
        marks = 3

    return display, payload, steps, marks

def solve(payload):
    a, b, c = payload["a"], payload["b"], payload["c"]
    disc = b**2 - 4*a*c
    if disc < 0:
        return []  # no real roots
    elif disc == 0:
        return [-b / (2*a)]
    else:
        root1 = (-b + math.sqrt(disc)) / (2*a)
        root2 = (-b - math.sqrt(disc)) / (2*a)
        return [root1, root2]

def accept(user_answer, payload, tol=1e-2):
    expected = solve(payload)
    if not expected:  # no real roots
        return str(user_answer).strip().lower() in ["no solution", "none", "no real roots"]
    try:
        if isinstance(user_answer, list):
            return all(
                any(compare_numbers(e, str(u), tol) for u in user_answer)
                for e in expected
            )
        else:
            return any(compare_numbers(e, str(user_answer), tol) for e in expected)
    except Exception:
        return False

def hints(payload):
    return [
        "Compute discriminant b² - 4ac.",
        "If it’s positive, expect two solutions; if 0, one solution; if negative, no real solution.",
        "Apply quadratic formula: (-b ± √disc) / (2a)."
    ]

def common_mistakes(payload):
    return [
        "Forgetting ± in formula.",
        "Miscalculating discriminant.",
        "Sign errors with -b."
    ]
