# backend/services/diagrams.py
import re
from diagrams.render_triangle_svg import render_triangle_svg

# e.g. "Right triangle legs 11 cm and 12 cm"
_TRI = re.compile(
    r"Right\s+triangle\s+legs?\s+(\d+(?:\.\d+)?)\s*(cm|mm|m)?\s+and\s+(\d+(?:\.\d+)?)\s*(cm|mm|m)?",
    re.I
)

def maybe_attach_triangle_diagram(prompt: str) -> str | None:
    m = _TRI.search(prompt)
    if not m:
        return None

    a = float(m.group(1))
    u1 = m.group(2) or "cm"
    b = float(m.group(3))
    u2 = m.group(4) or u1

    unit = u1 if u1 == u2 else u1
    url, _ = render_triangle_svg(a, b, unit)
    return url
