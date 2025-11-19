from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union

UNKNOWN = "unknown.topic"

# -----------------------------
# Topic rules (keep broad; refine iteratively)
# -----------------------------
RULES_RAW: List[Tuple[str, str]] = [
    # NUMBER
    (r"\b(percent|percentage|% of)\b",                    "number.percent_of_amount"),
    (r"\bfraction(s)?\b",                                 "number.frac_of_amount"),
    (r"\bratio\b",                                        "number.ratio.simplify"),
    (r"\b(round(ed|ing)?|nearest (10|100|thousand)|\b\d+\s*dp\b|\bsd\b|\bsf\b)\b",
                                                         "number.rounding"),
    (r"\b(add|plus|sum|subtract|minus|difference)\b",     "number.add_sub"),
    (r"\b(multiply|product|divide|quotient)\b",           "number.multiply_divide"),
    (r"\b(hcf|lcm|highest common factor|lowest common multiple|factor|multiple|prime)\b",
                                                         "number.factors_multiples"),
    (r"\b(index|indices|powers?)\b",                      "number.indices"),
    (r"\bstandard form\b",                                "number.standard_form"),
    (r"\b(compound interest|depreciation|appreciation)\b","number.compound_interest"),
    (r"\b(speed|distance|time|density|pressure|mass per|cost per|unit rate)\b",
                                                         "number.compound_measures"),
    (r"\bsurds?\b",                                       "number.surds"),

    # ALGEBRA
    (r"\bexpand( the)? brackets?\b",                      "algebra.expand.double"),
    (r"\bfactor(ise|ize)?\b",                             "algebra.quadratics.factorise"),
    (r"\bsolve\b.*\b([a-z]|x|y)\b",                       "algebra.solve.linear"),
    (r"\bsubstitute|substitution\b",                      "algebra.substitution"),
    (r"\bsimplify\b.*\b(expression|algebra)\b",           "algebra.simplify"),
    (r"\bquadratic(s)?\b",                                "algebra.quadratics.general"),
    (r"\bsequence(s)?|nth term\b",                        "algebra.sequences"),
    (r"\b(rearrang(e|ing)|make .* the subject|subject of the formula)\b",
                                                         "algebra.rearrange_formula"),
    (r"\b(y\s*=\s*mx\s*\+\s*c|gradient|intercept|linear graph)\b",
                                                         "algebra.graphs.linear"),
    (r"\b(two-?step linear equations?)\b",                "algebra.linear.twostep"),
    (r"\binequalit(y|ies)\b",                             "algebra.inequalities"),

    # GEOMETRY
    (r"\bpythagoras|hypotenuse\b",                        "geometry.pythagoras.hyp"),
    (r"\b(angle|angles?)\b.*\b(parallel|triangle|polygon|interior|exterior)\b",
                                                         "geometry.angles.triangles"),
    (r"\b(angle|angles?)\b",                              "geometry.angles.basic"),
    (r"\bcircle\b.*\btheorem(s)?\b",                      "geometry.circle.theorems"),
    (r"\barea\b.*\bcircle\b|\b\pi\s*r\^?2\b",             "geometry.area.circle"),
    (r"\bperimeter\b",                                    "geometry.perimeter.general"),
    (r"\bsurface area\b",                                 "geometry.surface_area"),
    (r"\bvolume\b",                                       "geometry.volume"),
    (r"\btransform(ation|s)?|reflection|rotation|translation|enlarge(ment)?\b",
                                                         "geometry.transformations"),
    (r"\b(sine|cosine|tan|trigonometry)\b",               "geometry.trig.right_angled"),

    # STATS / PROB
    (r"\b(mean|median|mode|range)\b",                     "stats.data.summary"),
    (r"\b(pie chart|bar chart|histogram|frequency table)\b",
                                                         "stats.graphs"),
    (r"\b(probability|tree diagram|mutually exclusive|independent)\b",
                                                         "stats.probability.basic"),
]

RULES: List[Tuple[re.Pattern, str]] = [(re.compile(p, re.I), t) for p, t in RULES_RAW]

# -----------------------------
# Helpers
# -----------------------------

def iter_json_files(root: Path) -> Iterable[Path]:
    """Yield all .json files under root (recursively)."""
    if root.is_file() and root.suffix.lower() == ".json":
        yield root
        return
    for p in root.rglob("*.json"):
        if p.is_file():
            yield p

def safe_read_text(fp: Path) -> str:
    """Read text with BOM tolerance."""
    return fp.read_text(encoding="utf-8-sig", errors="replace")

def load_json(fp: Path) -> Optional[dict]:
    txt = safe_read_text(fp)
    try:
        return json.loads(txt)
    except Exception:
        return None

def extract_prompt(obj: dict) -> Optional[str]:
    """
    Try common shapes:
    - {"prompt": "...", "topic": "..."}
    - {"question": "..."}
    - {"paper": {"questions":[...]}}   (we'll skip whole-paper files)
    - {"meta": {"prompt": "..."}}      (fallback)
    """
    if "prompt" in obj and isinstance(obj["prompt"], str):
        return obj["prompt"]
    if "question" in obj and isinstance(obj["question"], str):
        return obj["question"]
    meta = obj.get("meta")
    if isinstance(meta, dict) and isinstance(meta.get("prompt"), str):
        return meta["prompt"]
    # If this looks like a whole paper JSON, skip (not a single Q)
    if "paper" in obj and isinstance(obj["paper"], dict):
        return None
    return None

def current_topic(obj: dict) -> str:
    topic = obj.get("topic")
    if isinstance(topic, str) and topic.strip():
        return topic
    meta = obj.get("meta")
    if isinstance(meta, dict) and isinstance(meta.get("topic"), str):
        return meta["topic"]
    return UNKNOWN

def infer_topic(prompt: Optional[str]) -> str:
    if not prompt:
        return UNKNOWN
    text = " ".join(str(prompt).split())
    for pat, topic in RULES:
        if pat.search(text):
            return topic
    return UNKNOWN

def write_json(fp: Path, data: dict) -> None:
    fp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

# -----------------------------
# Main
# -----------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Normalize 'topic' for question JSON files.")
    ap.add_argument("--bank", required=True, help="Folder to scan, e.g. data/papers or data/papers/AQA")
    ap.add_argument("--dry-run", action="store_true", help="Analyze only; do not write")
    ap.add_argument("--limit", type=int, default=0, help="Only process first N files")
    ap.add_argument("--verbose", action="store_true", help="Print per-file changes")
    args = ap.parse_args()

    root = Path(args.bank).resolve()
    if not root.exists():
        print(f"❌ Path not found: {root}")
        return

    files = list(iter_json_files(root))
    if args.limit > 0:
        files = files[: args.limit]

    if not files:
        print(f"No JSON files found in {root}")
        return

    total = len(files)
    changed = 0
    bad = 0
    skipped_paper_files = 0
    before: Dict[str, int] = {}
    after: Dict[str, int] = {}

    for i, fp in enumerate(files, 1):
        obj = load_json(fp)
        if obj is None:
            bad += 1
            if args.verbose:
                print(f"⚠️  Bad JSON: {fp}")
            continue

        # Skip whole-paper JSONs
        if "paper" in obj and isinstance(obj["paper"], dict) and "questions" in obj["paper"]:
            skipped_paper_files += 1
            if args.verbose:
                print(f"↩︎ Skip whole-paper JSON: {fp.name}")
            continue

        old = current_topic(obj)
        before[old] = before.get(old, 0) + 1

        prompt = extract_prompt(obj)
        new = infer_topic(prompt)
        after[new] = after.get(new, 0) + 1

        if new != old:
            changed += 1
            if args.verbose:
                print(f"• {fp.name}: {old} → {new}")
            if not args.dry_run:
                obj["topic"] = new
                write_json(fp, obj)

        # progress heartbeat
        if args.verbose and i % 500 == 0:
            print(f"… {i}/{total}")

    print(f"Scanned: {total} | Updated: {changed} | Bad JSON: {bad} | Skipped whole papers: {skipped_paper_files}")

    def topn(d: Dict[str, int], n=10):
        return sorted(d.items(), key=lambda kv: kv[1], reverse=True)[:n]

    print("Top BEFORE:", topn(before))
    print("Top AFTER :", topn(after))
    if args.dry_run:
        print("Dry-run mode: no files modified.")

if __name__ == "__main__":
    main()


