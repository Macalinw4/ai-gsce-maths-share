# Maths Brain – Integration Notes

This folder provides the *maths logic* (your side). Each topic is a small module
with 5 callables registered in `maths_brain/topics/__init__.py` via `TOPICS`.

Partner (backend) can import `TOPICS` and call:
- **generator() -> (display, payload, steps, marks)**
- **solver(payload) -> expected_answer**
- **accept(expected_answer, payload_or_user_answer) -> bool**
- **hints(payload) -> list[str]**
- **mistakes(payload) -> list[str]**

> The backend owns HTTP, DB, users, progress, etc.  
> The maths brain owns question content, marking logic, teacher hints.

---

## Topic registry

```py
from maths_brain.topics import TOPICS

list(TOPICS.keys())
# e.g. [
#   "number.fractions.addsub",
#   "algebra.quadratic.formula.basic",
#   "algebra.simultaneous.linear.basic",
#   "algebra.expand.basic",
# ]
