# maths_brain/topics/fractions_addsub.py
import random
from fractions import Fraction
from maths_brain.utils import compare_numbers

# Optional: stable code string if you use it anywhere
CODE = "number.fractions.addsub"


def generate(seed=None):
    """Create: a/b (+|-) c/d  (seeded for reproducibility)"""
    rnd = random.Random(seed or random.randrange(1_000_000))

    n1, d1 = rnd.randint(2, 12), rnd.randint(2, 12)
    n2, d2 = rnd.randint(2, 12), rnd.randint(2, 12)
    op = rnd.choice(["+", "-"])

    display = f"Calculate: {n1}/{d1} {op} {n2}/{d2}"
    payload = {"n1": n1, "d1": d1, "n2": n2, "d2": d2, "op": op, "seed": seed}

    f1, f2 = Fraction(n1, d1), Fraction(n2, d2)
    result = f1 + f2 if op == "+" else f1 - f2
    steps = [
        f"Find the lowest common denominator of {d1} and {d2}.",
        f"Rewrite {n1}/{d1} and {n2}/{d2} with the common denominator.",
        f"Combine numerators using '{op}', keep the common denominator.",
        "Simplify to lowest terms."
    ]
    marks = 2
    return display, payload, steps, marks


def solve(payload):
    f1 = Fraction(payload["n1"], payload["d1"])
    f2 = Fraction(payload["n2"], payload["d2"])
    res = f1 + f2 if payload["op"] == "+" else f1 - f2
    # Return a simple fraction string (nice for showing 'expected')
    return f"{res.numerator}/{res.denominator}"


def accept(expected, user_answer, tol=1e-2):
    """Accept exact fraction or decimal equivalent (tolerant)."""
    return compare_numbers(expected, user_answer, tol)


def hints(payload):
    n1, d1 = payload["n1"], payload["d1"]
    n2, d2 = payload["n2"], payload["d2"]
    op     = payload["op"]
    return [
        f"Step 1: Look at denominators {d1} and {d2}. Find their lowest common multiple (LCM).",
        f"Step 2: Rewrite {n1}/{d1} and {n2}/{d2} using that denominator.",
        f"Step 3: Combine the numerators using '{op}'. Keep the common denominator.",
        "Step 4: Simplify the final fraction to lowest terms."
    ]


def common_mistakes(payload):
    return [
        "Adding or subtracting denominators directly (e.g. 1/2 + 1/3 = 2/5).",
        "Not converting BOTH fractions to a common denominator before combining.",
        "Arithmetic slip when scaling numerators/denominators to the common denominator.",
        "Losing the negative when subtracting (mixing up order).",
        "Leaving the final answer unsimplified (not lowest terms).",
    ]
