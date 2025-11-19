# backend/diagrams/render_triangle_svg.py
import os, math, time, uuid, sys

def project_root(start: str) -> str:
    """
    Walk up until we find a folder that contains either:
    - 'templates' or
    - 'static'
    Use that as the backend root.
    """
    cur = os.path.abspath(start)
    for _ in range(8):
        if os.path.isdir(os.path.join(cur, "templates")) or os.path.isdir(os.path.join(cur, "static")):
            return cur
        nxt = os.path.dirname(cur)
        if nxt == cur:
            break
        cur = nxt
    return os.path.abspath(start)

HERE = os.path.dirname(os.path.abspath(__file__))               # .../backend/diagrams
BACKEND = project_root(HERE)                                     # resolves to .../backend
TEMPLATES_DIR = os.path.join(BACKEND, "templates")
STATIC_DIR = os.path.join(BACKEND, "static")
OUT_DIR = os.path.join(STATIC_DIR, "diagrams")
TEMPLATE_PATH = os.path.join(TEMPLATES_DIR, "triangle_right.svg")

DEFAULT_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="320" height="280" viewBox="-10 -10 140 120">
  <polyline points="0,0 {ax},0 0,{by} 0,0" fill="none" stroke="black" stroke-width="2"/>
  <polyline points="0,0 10,0 10,10 0,10" fill="none" stroke="black" stroke-width="2"/>
  <text x="{ax_mid}" y="-3" font-size="9" text-anchor="middle">{label_a}</text>
  <text x="-3" y="{by_mid}" font-size="9" text-anchor="end">{label_b}</text>
  <text x="{ax_label}" y="{by_label}" font-size="9">{label_c}</text>
</svg>
"""

def ensure_dirs():
    os.makedirs(TEMPLATES_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    if not os.path.exists(TEMPLATE_PATH):
        with open(TEMPLATE_PATH, "w", encoding="utf-8") as f:
            f.write(DEFAULT_TEMPLATE)

def render_triangle_svg(a: float, b: float, label_units: str = "cm"):
    ensure_dirs()
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        tmpl = f.read()

    scale = 5.0
    ax = a * scale
    by = b * scale

    svg = tmpl.format(
        ax=f"{ax:.2f}",
        by=f"{by:.2f}",
        ax_mid=f"{ax/2:.2f}",
        by_mid=f"{by/2:.2f}",
        ax_label=f"{ax*0.55:.2f}",
        by_label=f"{by*0.35:.2f}",
        label_a=f"{a:g} {label_units}",
        label_b=f"{b:g} {label_units}",
        label_c=f"c = {math.hypot(a,b):.1f} {label_units}",
    )

    fname = f"tri_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}.svg"
    out_path = os.path.join(OUT_DIR, fname)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    public_url = f"/static/diagrams/{fname}"
    return public_url, out_path

if __name__ == "__main__":
    # allow optional CLI args: py diagrams\render_triangle_svg.py 11 12 cm
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 11
    b = float(sys.argv[2]) if len(sys.argv) > 2 else 12
    unit = sys.argv[3] if len(sys.argv) > 3 else "cm"

    url, path = render_triangle_svg(a, b, unit)
    print("✅ Triangle SVG generated")
    print("Backend root:", BACKEND)
    print("Templates dir:", TEMPLATES_DIR)
    print("Output dir:", OUT_DIR)
    print("URL:", url)
    print("FILE:", path)
