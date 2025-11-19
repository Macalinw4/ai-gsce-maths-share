# maths_brain/topics/ratio_share_basic.py
import random
from maths_brain.utils import compare_numbers

CODE = "number.ratio.share.basic"

def generate(seed=None):
    """
    Generate a simple 'share in a ratio' question.
    Examples:
      Share 84 in the ratio 3 : 4
      Divide 60 in the ratio 2 : 3 : 5
    """
    rnd = random.Random(seed or random.randrange(1_000_000))

    # Choose number of parts (2 or 3)
    parts_n = rnd.choice([2, 3])

    # Random ratio parts
    parts = [rnd.randint(1, 5) for _ in range(parts_n)]
    total_ratio = sum(parts)

    # Choose a total that's divisible by total_ratio for neat answers
    multiplier = rnd.randint(2, 10)
    total = total_ratio * multiplier

    # Compute each share
    shares = [total * p / total_ratio for p in parts]

    # Build readable ratio
    ratio_text = " : ".join(str(p) for p in parts)

    display = f"Share {total} in the ratio {ratio_text}."
    payload = {
        "total": total,
        "parts": parts,
        "shares": shares,
        "seed": seed,
    }

    steps = [
        f"Step 1: Add the parts of the ratio: {parts} → total = {total_ratio}.",
        "Step 2: Divide the amount by the total number of parts.",
        f"Step 3: Multiply each ratio part by that value ({total}/{total_ratio}).",
        "Step 4: Write each final share.",
    ]
    marks = 3
    return display, payload, steps, marks


def solve(payload):
    return payload["shares"]


def accept(expected, user_answer, tol=1e-2):
    """
    Accept if user gives all shares correctly, in order or any order (same numbers).
    """
    try:
        # try to parse comma-separated input
        if isinstance(user_answer, str):
            parts = [float(x.strip()) for x in user_answer.replace("[", "").replace("]", "").split(",")]
        elif isinstance(user_answer, list):
            parts = [float(x) for x in user_answer]
        else:
            return False
    except Exception:
        return False

    if len(parts) != len(expected):
        return False

    # compare numerically (order-insensitive)
    exp_sorted = sorted(expected)
    usr_sorted = sorted(parts)
    return all(abs(e - u) <= tol for e, u in zip(exp_sorted, usr_sorted))


def hints(payload):
    total = payload["total"]
    parts = payload["parts"]
    total_ratio = sum(parts)
    return [
        f"Add the parts: {parts} → {total_ratio}.",
        f"Divide {total} by {total_ratio} to find the value of one part.",
        "Multiply that value by each ratio number to find each share.",
        "If the question gives units (e.g., £, kg), include them in your answer.",
    ]


def common_mistakes(payload):
    return [
        "Adding instead of dividing the total by the sum of the ratio parts.",
        "Forgetting to multiply each part by the unit value.",
        "Giving only one share instead of all shares.",
        "Not simplifying the ratio or mixing up the order of parts.",
    ]
