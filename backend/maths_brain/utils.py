from fractions import Fraction
import math

def parse_number(x):
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip()
    if "/" in s:
        try:
            return float(Fraction(s))
        except Exception:
            pass
    try:
        return float(s)
    except Exception:
        return None


def compare_numbers(expected, given, tol=1e-2):
    ex = parse_number(expected)
    gv = parse_number(given)
    if ex is None or gv is None:
        return False
    return math.isclose(ex, gv, rel_tol=0.0, abs_tol=tol)


def normalise_expr(s: str) -> str:
    # normalise (UK spelling) – used by algebra_expand_basic.accept()
    return "".join(str(s).lower().replace(" ", "").replace("−", "-"))


