# maths_brain/topics/collect_like_terms_basic.py
import random
from maths_brain.utils import normalise_expr

CODE = "algebra.collect.like_terms.basic"

def generate(seed=None):
    rnd = random.Random(seed or random.randrange(1_000_000))

    # randomly choose variable and number of terms
    var = rnd.choice(["x", "y", "a", "b"])
    coeffs = [rnd.randint(1, 6) for _ in range(3)]
    consts = [rnd.randint(1, 10) for _ in range(2)]
    signs = [rnd.choice(["+", "-"]) for _ in range(4)]

    # build expression like "3x + 2x - 5 + x"
    expr_parts = [f"{coeffs[0]}{var}"]
    expr_parts.append(f"{signs[0]} {coeffs[1]}{var}")
    expr_parts.append(f"{signs[1]} {consts[0]}")
    expr_parts.append(f"{signs[2]} {coeffs[2]}{var}")
    expr_parts.append(f"{signs[3]} {consts[1]}")
    display = "Simplify: " + " ".join(expr_parts)

    payload = {
        "var": var,
        "coeffs": coeffs,
        "consts": consts,
        "signs": signs,
        "seed": seed,
    }

    # combine algebraically
    total_coeff = coeffs[0]
    sign_index = 0
    for s, c in zip(signs, coeffs[1:] + consts):
        if sign_index < 2:
            if s == "+": total_coeff += c
            else: total_coeff -= c
        sign_index += 1

    const_total = 0
    # compute constants with correct signs
    for s, c in zip(signs[1:], consts):
        if s == "+": const_total += c
        else: const_total -= c

    # build simplified form
    parts = []
    if total_coeff == 1:
        parts.append(f"{var}")
    elif total_coeff == 0:
        parts.append("")
    else:
        parts.append(f"{total_coeff}{var}")

    if const_total != 0:
        sign = "+" if const_total > 0 else "-"
        parts.append(f" {sign} {abs(const_total)}")

    simplified = "".join(parts).strip()

    steps = [
        f"Identify all {var}-terms and all constants.",
        "Add or subtract the coefficients of the like terms.",
        "Combine the constants separately.",
        "Write the simplified expression."
    ]
    marks = 2
    return display, payload, steps, marks

def solve(payload):
    var = payload["var"]
    coeffs = payload["coeffs"]
    consts = payload["consts"]
    signs = payload["signs"]

    # sum coefficients and constants
    coeff_sum = coeffs[0]
    const_sum = 0
    for i, s in enumerate(signs):
        if i == 0:
            if s == "+": coeff_sum += coeffs[1]
            else: coeff_sum -= coeffs[1]
        elif i == 1:
            if s == "+": const_sum += consts[0]
            else: const_sum -= consts[0]
        elif i == 2:
            if s == "+": coeff_sum += coeffs[2]
            else: coeff_sum -= coeffs[2]
        elif i == 3:
            if s == "+": const_sum += consts[1]
            else: const_sum -= consts[1]

    parts = []
    if coeff_sum == 1:
        parts.append(f"{var}")
    elif coeff_sum == 0:
        parts.append("")
    else:
        parts.append(f"{coeff_sum}{var}")

    if const_sum != 0:
        sign = "+" if const_sum > 0 else "-"
        parts.append(f" {sign} {abs(const_sum)}")

    return "".join(parts).strip()

def accept(expected, user_answer):
    return normalise_expr(expected) == normalise_expr(user_answer)

def hints(payload):
    var = payload["var"]
    return [
        f"Step 1: Identify all the terms with {var}.",
        "Step 2: Add or subtract their coefficients.",
        "Step 3: Combine all constant terms separately.",
        "Step 4: Write the final simplified expression."
    ]

def common_mistakes(payload):
    return [
        "Mixing up constants with variable terms.",
        "Sign errors when subtracting coefficients.",
        "Dropping a negative sign.",
        "Writing the expression in an unsimplified form (e.g., not combining constants).",
    ]
