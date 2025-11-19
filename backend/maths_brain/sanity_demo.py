# maths_brain/sanity_demo.py
from maths_brain.topics import TOPICS

def _maybe_call(fn, payload):
    if not callable(fn):
        return []
    try:
        return fn(payload)          # functions that expect payload
    except TypeError:
        try:
            return fn()             # functions with no parameters
        except Exception:
            return []
    except Exception:
        return []

def run(topic_code: str):
    entry = TOPICS[topic_code]

    display, payload, steps, marks = entry["generator"]()
    result   = entry["solver"](payload)
    accepted = entry["accept"](result, payload)

    hints    = _maybe_call(entry.get("hints"), payload)
    mistakes = _maybe_call(entry.get("mistakes"), payload)

    print("\n==============================")
    print(f"Topic: {topic_code}")
    print(f"Question: {display}")
    print(f"Marks: {marks} | ok={accepted}")
    print("Steps (teacher notes):", steps)
    print("Hints:", hints)
    print("Common mistakes:", mistakes)

if __name__ == "__main__":
    for code in TOPICS.keys():
        run(code)
    print("\nAll topics tested.\n")

