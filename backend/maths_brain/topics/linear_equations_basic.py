# maths_brain/topics/linear_equations_basic.py
import random
from maths_brain.utils import compare_numbers

CODE = "algebra.linear.equations.basic"

def generate(seed=None):
    """
    Generates simple one-/two-step linear equations with a unique real solution.
    Forms used (random):
      1) x + b = c
      2) ax + b = c
      3) (x / a) + b = c   (we rewrite as x/a + b = c)
    Returns: display, payload, steps, marks
    """
    rnd = random.Random(seed or random.randrange(1_000_000))

    form = rnd.choice([1, 2, 3])

    if form == 1:
        # x + b = c  → x = c - b
        b = rnd.randint(-12, 12)
        c = rnd.randint(-12, 12)
        # ensure not trivial
        while c == b:
            c = rnd.randint(-12, 12)
        display = f"Solve: x + {b} = {c}"
        payload = {"form": form, "a": 1, "b": b, "c": c, "seed": seed}

        steps = [
            "Isolate x by undoing the +b.",
            f"Subtract {b} from both sides.",
            "Simplify the right-hand side."
        ]
        marks = 2
        return display, payload, steps, marks

    elif form == 2:
        # a x + b = c  → x = (c - b)/a
        a = rnd.randint(2, 9) * rnd.choice([1, -1])
        b = rnd.randint(-12, 12)
        c = rnd.randint(-12, 12)
        # avoid a = 0
        if a == 0: a = 2
        display = f"Solve: {a}x + {b} = {c}"
        payload = {"form": form, "a": a, "b": b, "c": c, "seed": seed}

        steps = [
            "Move the constant to the right by subtracting b on both sides.",
            f"Compute (c - b) = ({c} - {b}).",
            f"Divide both sides by {a} to solve for x."
        ]
        marks = 2
        return display, payload, steps, marks

    else:
        # x/a + b = c  → x/a = c - b → x = a(c - b)
        a = rnd.randint(2, 9) * rnd.choice([1, -1])
        b = rnd.randint(-9, 9)
        c = rnd.randint(-12, 12)
        if a == 0: a = 3
        display = f"Solve: x/{a} + {b} = {c}"
        payload = {"form": form, "a": a, "b": b, "c": c, "seed": seed}

        steps = [
            "Subtract b from both sides to isolate the x/a term.",
            f"Compute (c - b) = ({c} - {b}).",
            f"Multiply both sides by {a} to solve for x."
        ]
        marks = 2
        return display, payload, steps, marks


def solve(payload):
    form, a, b, c = payload["form"], payload["a"], payload["b"], payload["c"]
    if form == 1:
        # x + b = c
        return c - b
    elif form == 2:
        # a x + b = c
        return (c - b) / a
    else:
        # x/a + b = c
        return a * (c - b)


def accept(expected, user_answer, tol=1e-2):
    """Numeric acceptance with tolerance; allow integers, decimals, or fractions."""
    return compare_numbers(expected, user_answer, tol)


def hints(payload):
    form, a, b, c = payload["form"], payload["a"], payload["b"], payload["c"]
    if form == 1:
        return [
            "Undo the addition by subtracting the same number from both sides.",
            f"Compute x = {c} - {b}.",
        ]
    elif form == 2:
        return [
            "First, undo the +b by subtracting b from both sides.",
            f"Then divide both sides by {a} to isolate x.",
        ]
    else:
        return [
            "Undo the +b by subtracting b from both sides.",
            "You now have x/a on the left; multiply both sides by a to solve for x.",
        ]


def common_mistakes(payload):
    return [
        "Not performing the same operation on both sides.",
        "Sign errors when adding/subtracting the constant.",
        "Dividing (or multiplying) the wrong side or only part of an expression.",
        "Arithmetic slips when computing c - b.",
    ]
