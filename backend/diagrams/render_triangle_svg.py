import os, math, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
TEMPLATES_DIR = os.path.join(BACKEND, "templates")
OUT_DIR = os.path.join(BACKEND, "static", "diagrams")
TEMPLATE_PATH = os.path.join(TEMPLATES_DIR, "triangle_right.svg")

DEFAULT_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="320" height="280" viewBox="-10 -10 140 120">
  <polyline points="0,0 {ax},0 0,{by} 0,0" fill="none" stroke="black" stroke-width="2"/>
  <polyline points="0,0 10,0 10,10 0,10" fill="none" stroke="black" stroke-width="2"/>
  <text x="{ax_mid}" y="-3" font-size="9" text-anchor="middle">{label_a}</text>
  <text x="-3" y="{by_mid}" font-size="9" text-anchor="end">{label_b}</text>
  <text x="{ax_label}" y="{by_label}" font-size="9">{label_c}</text>
</svg>
"""

def ensure_template_exists():
    os.makedirs(TEMPLATES_DIR, exist_ok=True)
    if not os.path.exists(TEMPLATE_PATH):
        with open(TEMPLATE_PATH, "w", encoding="utf-8") as f:
            f.write(DEFAULT_TEMPLATE)

def render_triangle_svg(a: float, b: float, label_units: str = "cm"):
    ensure_template_exists()
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        tmpl = f.read()
    scale = 5.0
    ax = a * scale
    by = b * scale
    svg = tmpl.format(
        ax=f"{ax:.2f}", by=f"{by:.2f}",
        ax_mid=f"{ax/2:.2f}", by_mid=f"{by/2:.2f}",
        ax_label=f"{ax*0.55:.2f}", by_label=f"{by*0.35:.2f}",
        label_a=f"{a:g} {label_units}",
        label_b=f"{b:g} {label_units}",
        label_c=f"c = {math.hypot(a,b):.1f} {label_units}",
    )
    os.makedirs(OUT_DIR, exist_ok=True)
    fname = f"tri_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}.svg"
    out_path = os.path.join(OUT_DIR, fname)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return f"/static/diagrams/{fname}", out_path

if __name__ == "__main__":
    url, path = render_triangle_svg(11, 12, "cm")
    print("✅ Triangle SVG generated")
    print("URL:", url)
    print("FILE:", path)
