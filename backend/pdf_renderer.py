# pdf_renderer.py
import os
import re
import shutil
import tempfile
import subprocess
from typing import Dict, Any, Optional
from jinja2 import Template

# ---------- LaTeX template (Jinja2) ----------
# Minimal, clean GCSE paper layout with header, page numbers, and optional solutions.
LATEX_TEMPLATE = r"""
\documentclass[12pt,a4paper]{article}
\usepackage[margin=1in]{geometry}
\usepackage{amsmath, amssymb}
\usepackage{enumitem}
\usepackage{lastpage}
\usepackage{fancyhdr}
\usepackage{hyperref}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{graphicx}
\usepackage{xcolor}

\hypersetup{colorlinks=true, linkcolor=black, urlcolor=black}

\pagestyle{fancy}
\fancyhf{}
\lhead{GCSE Mathematics — {{ meta.examBoard }} (Grade {{ meta.grade }})}
\rhead{Paper ID: {{ paper_id }}}
\cfoot{\thepage\ of \pageref{LastPage}}

\setlist[enumerate]{itemsep=1.2em, topsep=0.3em, leftmargin=*}
\setlist[itemize]{itemsep=0.3em}

\begin{document}

% ---------- Cover ----------
{\Large \textbf{GCSE Mathematics Paper}}\\[0.25em]
{\large Board: \textbf{{ meta.examBoard }} \quad Grade: \textbf{{ meta.grade }}}\\[0.25em]
{\normalsize Topics: {{ topics_line }}}\\[0.25em]
{\normalsize Total Questions: {{ meta.numQuestions }}}

\vspace{1em}
\hrule
\vspace{0.6em}
\textit{Answer all questions. Show full working. Calculators may be used unless otherwise stated.}
\vspace{0.6em}
\hrule
\vspace{1.2em}

% ---------- Questions ----------
\section*{Questions}
\begin{enumerate}
{% for q in questions %}
  \item
  {{ q.prompt_tex }}
  {% if q.marks is not none %}
  \hfill \textit{({{ q.marks }} mark{{ '' if q.marks|int == 1 else 's' }})}
  {% endif %}
  {% if q.space_lines > 0 %}
  \vspace{0.4em}
  \par
  \vspace{{ "1em" if q.space_lines < 4 else "2em" }}
  {% endif %}
{% endfor %}
\end{enumerate}

{% if include_solutions and solutions|length > 0 %}
\newpage
\section*{Worked Solutions}
\begin{enumerate}
{% for s in solutions %}
  \item {{ s.solution_tex }}
{% endfor %}
\end{enumerate}
{% endif %}

\end{document}
"""

# ---------- Helpers ----------
_LATEX_SPECIALS = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "\\": r"\textbackslash{}",
}

def escape_latex(s: Optional[str]) -> str:
    if not s:
        return ""
    # If the question already contains LaTeX math like \( \) or $$ $$, we don't try to be smart;
    # we just escape plain-text specials and leave math untouched.
    def repl(match):
        ch = match.group(0)
        return _LATEX_SPECIALS.get(ch, ch)
    return re.sub(r'[&%$#_\{\}~^\\]', repl, s)

def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

# ---------- Render to PDF ----------
def render_paper_to_pdf(
    paper_json: Dict[str, Any],
    include_solutions: bool = False,
    cache_dir: str = "./pdfs",
) -> bytes:
    """
    Render a paper JSON to PDF bytes via pdflatex.
    Caches to cache_dir/paper_<paper_id>.pdf if possible.
    """
    paper_id = paper_json.get("paper_id") or "paper"
    meta = paper_json.get("meta") or {}
    questions = paper_json.get("questions") or []
    topics = meta.get("topics") or []

    # Cache check
    _ensure_dir(cache_dir)
    cache_path = os.path.join(cache_dir, f"paper_{paper_id}.pdf")
    if os.path.isfile(cache_path):
        with open(cache_path, "rb") as f:
            return f.read()

    # Prepare template data
    # Convert prompts/solutions to LaTeX-safe content.
    q_items = []
    s_items = []
    for q in questions:
        prompt = q.get("prompt") or ""
        solution = q.get("solution") or q.get("answer") or ""
        # If your prompts already contain LaTeX, you can optionally skip escaping around math blocks.
        q_items.append({
            "prompt_tex": escape_latex(prompt),
            "marks": q.get("marks"),
            "space_lines": int(q.get("space_lines") or 3),  # give some space for answers
        })
        if include_solutions and solution:
            s_items.append({
                "solution_tex": escape_latex(solution),
            })

    topics_line = ", ".join(topics) if topics else "Mixed"

    tex = Template(LATEX_TEMPLATE).render(
        paper_id=paper_id,
        meta=meta,
        questions=q_items,
        solutions=s_items,
        include_solutions=include_solutions,
        topics_line=escape_latex(topics_line),
    )

    # Run pdflatex in a temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_path = os.path.join(tmpdir, "paper.tex")
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(tex)

        # Run pdflatex twice to resolve ToC/refs if needed (lightweight)
        cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"]
        for _ in range(2):
            proc = subprocess.run(
                cmd,
                cwd=tmpdir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=60,
            )
            if proc.returncode != 0:
                snippet = (proc.stdout or proc.stderr)[-2000:]
                raise RuntimeError(f"pdflatex failed:\n{snippet}")

        pdf_path = os.path.join(tmpdir, "paper.pdf")
        if not os.path.isfile(pdf_path):
            raise RuntimeError("pdflatex did not produce paper.pdf")

        # Cache and return
        shutil.copyfile(pdf_path, cache_path)
        with open(cache_path, "rb") as f:
            return f.read()
