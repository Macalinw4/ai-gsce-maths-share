# maths_brain/topics/algebra_expand_basic.py
import random
from maths_brain.utils import normalise_expr

CODE = "algebra.expand.basic"

def generator(seed=None):
    rnd = random.Random(seed or random.randrange(1_000_000))

    a = rnd.randint(2, 6)
    b = rnd.randint(2, 9)
    sign = rnd.choice(["+", "-"])

    display = f"Expand: {a}(x {sign} {b})"
    payload = {"a": a, "b": b, "sign": sign, "seed": seed}

    steps = [
        "Distribute the number outside the bracket to both terms inside.",
        f"Multiply {a} × x and {a} × {b}.",
        "Write the simplified result."
    ]
    marks = 2
    return display, payload, steps, marks


def solver(payload):
    a, b, sign = payload["a"], payload["b"], payload["sign"]
    const = a * b
    if sign == "+":
        return f"{a}x + {const}"
    else:
        return f"{a}x - {const}"


def accept(expected, user_answer):
    """String equality ignoring spaces/case/minus symbol variants."""
    return normalise_expr(expected) == normalise_expr(user_answer)


def hints(payload):
    a, b, sign = payload["a"], payload["b"], payload["sign"]
    return [
        f"Step 1: Multiply {a} by x to get {a}x.",
        f"Step 2: Multiply {a} by {b} and keep the '{sign}' sign.",
        "Step 3: Combine both terms for your final expression."
    ]


def common_mistakes(payload):
    return [
        "Forgetting to multiply the number by both terms in the bracket.",
        "Changing the sign incorrectly when expanding.",
        "Adding the numbers instead of multiplying to get the constant term.",
        "Leaving out the x term.",
    ]
