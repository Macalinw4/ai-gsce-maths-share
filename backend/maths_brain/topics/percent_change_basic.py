# maths_brain/topics/percent_change_basic.py
import random
from maths_brain.utils import compare_numbers

CODE = "number.percent.change.basic"

def generate():
    value = random.choice([40, 60, 80, 120, 200, 350])
    percent = random.choice([5, 10, 12.5, 15, 20, 25])
    direction = random.choice(["increase", "decrease"])
    display = f"{direction.title()} {percent}% of {value}"
    payload = {"value": value, "percent": percent, "direction": direction}
    steps = [
        f"Find {percent}% of {value}.",
        "If increase: add to original. If decrease: subtract from original.",
        "Only round if the question asks."
    ]
    marks = 2
    return display, payload, steps, marks


def solve(payload):
    v, p, d = payload["value"], payload["percent"], payload["direction"]
    change = v * (p / 100)
    return v + change if d == "increase" else v - change


def accept(expected, given):
    try:
        g = float(given)
    except Exception:
        return False
    return compare_numbers(expected, g, tolerance=0.01)


def hints(payload):
    v, p, d = payload["value"], payload["percent"], payload["direction"]
    add_sub = "add" if d == "increase" else "subtract"
    return [
        f"1% of {v} = {v/100}.",
        f"{p}% of {v} = {v * (p/100)}.",
        f"{d.title()} means {add_sub} the change from the original."
    ]


def common_mistakes(payload):
    return [
        "Using p as a whole number instead of p%.",
        "Adding/subtracting p points instead of p%.",
        "Rounding too early."
    ]
