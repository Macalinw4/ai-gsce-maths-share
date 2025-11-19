# maths_brain/topics/rounding_sf_dp.py
import random
from maths_brain.utils import compare_numbers

CODE = "number.rounding.sf_dp"

def generate(seed=None):
    """
    Generates a rounding question:
      - to decimal places (dp)
      - or to significant figures (sf)
    """
    rnd = random.Random(seed or random.randrange(1_000_000))

    # choose form: dp or sf
    form = rnd.choice(["dp", "sf"])

    # generate a random number
    number = rnd.uniform(10, 9999) if form == "sf" else rnd.uniform(0.1, 999.999)
    number = round(number, rnd.randint(2, 4))

    if form == "dp":
        places = rnd.choice([1, 2, 3])
        display = f"Round {number} to {places} decimal place{'s' if places > 1 else ''}."
        rounded = round(number, places)
    else:
        figs = rnd.choice([1, 2, 3])
        display = f"Round {number} to {figs} significant figure{'s' if figs > 1 else ''}."
        rounded = round_sigfigs(number, figs)

    payload = {
        "number": number,
        "form": form,
        "places": locals().get("places"),
        "figs": locals().get("figs"),
        "seed": seed,
    }

    steps = [
        f"Identify which digit is the last to keep ({'decimal places' if form == 'dp' else 'significant figures'}).",
        "Look at the next digit to decide whether to round up or leave the same.",
        "Write the number rounded correctly.",
    ]
    marks = 1
    return display, payload, steps, marks


def round_sigfigs(num, sig_figs):
    """Round a number to given significant figures."""
    import math
    if num == 0:
        return 0
    return round(num, sig_figs - int(math.floor(math.log10(abs(num)))) - 1)


def solve(payload):
    num = payload["number"]
    if payload["form"] == "dp":
        return round(num, payload["places"])
    else:
        return round_sigfigs(num, payload["figs"])


def accept(expected, user_answer, tol=1e-2):
    """Accept numeric answers with tolerance."""
    return compare_numbers(expected, user_answer, tol)


def hints(payload):
    if payload["form"] == "dp":
        return [
            f"Find the digit {payload['places']} place(s) after the decimal point.",
            "Look at the next digit to see if you need to round up.",
            "Write the result to the required decimal places.",
        ]
    else:
        return [
            f"Count {payload['figs']} significant figure(s) from the first non-zero digit.",
            "Look at the next digit to decide whether to round up.",
            "Write the rounded number keeping the same scale.",
        ]


def common_mistakes(payload):
    return [
        "Rounding the wrong digit (confusing dp with sf).",
        "Rounding too early when doing multi-step problems.",
        "Adding or removing zeros incorrectly when rounding to significant figures.",
        "Forgetting to keep the decimal point in the right place.",
    ]
