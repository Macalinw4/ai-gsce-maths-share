
from maths_brain.topics import TOPICS

def run_topic(topic_code: str):
    entry = TOPICS[topic_code]

    # Generate a question
    display, payload, steps, marks = entry["generator"]()
    print("\n---", topic_code, "---")
    print("Q:", display)
    print("Steps:", steps)
    print("Marks:", marks)

    # Check with exact answer (should be True)
    exact = entry["solver"](payload)
    ok_exact = entry["accept"](exact, payload)
    print("Check (exact):", ok_exact, "| Expected:", exact)

    # Check a wrong answer (should be False)
    wrong = "1/1"
    ok_wrong = entry["accept"](wrong, payload)
    print("Check (wrong=1/1):", ok_wrong, "| Expected:", exact)

if __name__ == "__main__":
    # Try any of your registered topics here:
    run_topic("algebra.simultaneous.linear.basic")
    # run_topic("algebra.quadratic")  # uncomment once quadratic is registered


