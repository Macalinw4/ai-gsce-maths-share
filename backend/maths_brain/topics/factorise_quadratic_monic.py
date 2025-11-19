# maths_brain/topics/factorise_quadratic_monic.py
import random
import re
from maths_brain.utils import normalise_expr

CODE = "algebra.factorise.quadratic.monic"

def generate(seed=None):
    """
    Generate a monic quadratic x^2 + bx + c that factorises over Z:
      (x + p)(x + q) with p, q integers.
    We pick p, q, then set b = p + q, c = p*q.
    """
    rnd = random.Random(seed or random.randrange(1_000_000))

    # choose integer roots p, q (allow negatives, avoid 0 too often)
    while True:
        p = rnd.randint(-9, 9)
        q = rnd.randint(-9, 9)
        # avoid both zero and too trivial forms repeatedly
        if (p, q) != (0, 0) and not (abs(p) <= 1 and abs(q) <= 1 and rnd.random() < 0.5):
            break

    b = p + q
    c = p * q

    display = f"Factorise: x^2 + {b}x + {c}"
    payload = {"b": b, "c": c, "p": p, "q": q, "seed": seed}

    steps = [
        "Find two integers p and q such that p·q = c and p + q = b.",
        f"Here, c = {c} and b = {b}.",
        "Write the factorised form as (x + p)(x + q).",
    ]
    marks = 3
    return display, payload, steps, marks


def solve(payload):
    """
    Return the factorised form as a nicely formatted string.
    Example: (x + 3)(x - 2)
    """
    p, q = payload["p"], payload["q"]
    def term(t):
        if t >= 0: return f"(x + {t})"
        else:     return f"(x - {abs(t)})"
    # Order-insensitive; just sort for a stable display
    p_, q_ = sorted([p, q])
    return f"{term(p_)}{term(q_)}"


# ---- acceptance helpers ----

_factor_pat = re.compile(r"^\((?P<v>[a-z])(?P<s1>[+-])(?P<n1>\d+)\)\((?P=v)(?P<s2>[+-])(?P<n2>\d+)\)$")

def _try_parse_factorised(ans: str):
    """
    Try to parse strings like:
      (x+3)(x-2) , (x + 3)(x - 2)
    Returns (var, p, q) where p, q are the integers in (x+p)(x+q),
    ignoring order. Returns None if it doesn't match.
    """
    s = normalise_expr(ans)  # lower-case, strip spaces, normalise minus
    m = _factor_pat.match(s)
    if not m:
        return None
    v  = m.group("v")
    s1 = 1 if m.group("s1") == "+" else -1
    s2 = 1 if m.group("s2") == "+" else -1
    p  = s1 * int(m.group("n1"))
    q  = s2 * int(m.group("n2"))
    return v, p, q


def accept(expected, user_answer):
    """
    Accept if:
      - user gives the correct factorised form (x+p)(x+q), in ANY order, or
      - user gives an algebraically equivalent factorisation with spaces/case differences, or
      - (optionally) user gives the same expanded quadratic x^2+bx+c exactly.
    """
    # 1) Try factorised form
    parsed = _try_parse_factorised(str(user_answer))
    if parsed is not None:
        _, up, uq = parsed
        # order-insensitive
        ep, eq = _expected_roots_from_expected_string(expected)
        return {up, uq} == {ep, eq}

    # 2) Fallback: accept exact expanded equality (not required in exams, but nice)
    #    We only do a simple textual check here:
    return normalise_expr(user_answer) == _expanded_expected_text(expected)


def _expected_roots_from_expected_string(exp_str: str):
    """
    Given our own expected '(x + p)(x + q)' string, recover p, q.
    """
    m = _try_parse_factorised(exp_str)
    if not m:
        # Should not happen with our own output
        return None, None
    _, p, q = m
    return p, q


def _expanded_expected_text(exp_str: str):
    """
    Build 'x^2 + bx + c' from the expected factorised form, to allow textual check
    when users give expanded form.
    """
    p, q = _expected_roots_from_expected_string(exp_str)
    b = p + q
    c = p * q
    # Simple canonical text for comparison
    return normalise_expr(f"x^2 + {b}x + {c}")


def hints(payload):
    b, c = payload["b"], payload["c"]
    return [
        f"Look for two integers p and q with p·q = {c} and p + q = {b}.",
        "Once you find them, write (x + p)(x + q).",
        "Check by expanding to make sure you get x^2 + bx + c."
    ]


def common_mistakes(payload):
    return [
        "Picking p and q that multiply to c but do NOT add to b.",
        "Sign errors (e.g., using (x−p)(x−q) when c is negative).",
        "Forgetting that the coefficient of x^2 is 1 (monic case).",
        "Not checking by expansion.",
    ]
