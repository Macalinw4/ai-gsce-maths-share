// frontend/app/lib/api.js
const API_URL =
    process.env.NEXT_PUBLIC_API_URL?.trim() || "http://127.0.0.1:8012";

// Small helper: JSON fetch with good errors
async function jsonFetch(url, opts = {}) {
    const res = await fetch(url, {
        ...opts,
        headers: {
            "Content-Type": "application/json",
            ...(opts.headers || {}),
        },
    });
    if (!res.ok) {
        // try to extract error JSON/text for debugging
        let detail = "";
        try {
            detail = await res.text();
        } catch (_) { }
        throw new Error(`${res.status} ${res.statusText} :: ${detail}`);
    }
    return res.json();
}

/* -----------------------------
   A) Legacy per-question helpers
   (keeps your old /app/page.tsx working)
------------------------------ */
export async function apiGenerate(topic, difficulty = "easy") {
    return jsonFetch(`${API_URL}/generate`, {
        method: "POST",
        body: JSON.stringify({ topic, difficulty }),
    });
}

export async function apiCheck(qid, user_answer, payload = null) {
    return jsonFetch(`${API_URL}/check`, {
        method: "POST",
        body: JSON.stringify({ qid, user_answer, payload }),
    });
}

/* -----------------------------
   B) New full-paper helpers
------------------------------ */
export async function generatePaper({
    board,
    grade,
    numQuestions,
    selectedTopics,
    includeSolutions,
}) {
    const body = {
        examBoard: board,                            // string: "EDEXCEL" | "AQA" | "OCR"
        grade: Number(grade),                        // must be a number
        numQuestions: Number(numQuestions),          // must be a number
        selectedTopics: Array.isArray(selectedTopics) ? selectedTopics : [],
        includeSolutions: !!includeSolutions,
    };
    return jsonFetch(`${API_URL}/paper/generate`, {
        method: "POST",
        body: JSON.stringify(body),
    });
}

export async function fetchPaper(paperId) {
    return jsonFetch(`${API_URL}/paper/${paperId}`);
}

export function downloadPaperPdf(paperId) {
    const url = `${API_URL}/paper/${paperId}/pdf`;
    // fire a download
    const a = document.createElement("a");
    a.href = url;
    a.download = `gcse_maths_paper_${paperId}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    return url;
}

