// frontend/app/paper/page.tsx
"use client";

import React, { useMemo, useState } from "react";
import { generatePaper, getPaper, getPaperPdfBlob } from "../../lib/api"; // ← correct path from /app/paper

// ---- Topic groups (codes must match your backend) ----
const TOPIC_GROUPS: Record<string, string[]> = {
    Algebra: [
        "algebra.expand.double",
        "algebra.linear.twostep",
        "algebra.quadratics.factorise",
    ],
    "Geometry & Measures": ["geometry.pythagoras.hyp"],
    Number: ["number.add_sub", "number.frac_of_amount", "number.percent_of_amount"],
    Statistics: ["stats.mean.small"],
};

const EXAM_BOARDS = ["EDEXCEL", "AQA", "OCR"] as const;
type ExamBoard = (typeof EXAM_BOARDS)[number];

export default function PaperPage() {
    // form state
    const [board, setBoard] = useState<ExamBoard>("EDEXCEL");
    const [grade, setGrade] = useState<number>(7);
    const [numQuestions, setNumQuestions] = useState<number>(20);
    const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
    const [includeSolutions, setIncludeSolutions] = useState<boolean>(false);

    // results
    const [paperId, setPaperId] = useState<string | null>(null);
    const [paperJSON, setPaperJSON] = useState<any | null>(null);
    const [loading, setLoading] = useState<boolean>(false);
    const [downloading, setDownloading] = useState<boolean>(false);

    const allTopics = useMemo(() => Object.values(TOPIC_GROUPS).flat(), []);

    function toggleTopic(code: string) {
        setSelectedTopics((prev) =>
            prev.includes(code) ? prev.filter((c) => c !== code) : [...prev, code]
        );
    }

    async function onGenerate() {
        setLoading(true);
        setPaperId(null);
        setPaperJSON(null);

        try {
            // ✅ payload expected by /paper/generate
            const payload = {
                examBoard: board,                          // "EDEXCEL" | "AQA" | "OCR"
                grade: String(grade) as `${number}`,       // API expects string "1".."9"
                numQuestions: Math.max(1, Math.min(60, numQuestions)),
                topics: selectedTopics.length ? selectedTopics : allTopics,
                includeSolutions,                          // if your backend supports this flag
            };

            const data = await generatePaper(payload);
            setPaperId(data.paper_id);
            setPaperJSON(data);
        } catch (err: any) {
            alert(`Paper generate failed: ${err?.message ?? err}`);
        } finally {
            setLoading(false);
        }
    }

    async function onDownloadPdf() {
        if (!paperId) return;
        setDownloading(true);
        try {
            const blob = await getPaperPdfBlob(paperId);
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `paper_${paperId}.pdf`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
        } catch (err: any) {
            alert(`PDF download failed: ${err?.message ?? err}`);
        } finally {
            setDownloading(false);
        }
    }

    async function refreshJson() {
        if (!paperId) return;
        try {
            const data = await getPaper(paperId);
            setPaperJSON(data);
        } catch (err: any) {
            alert(`Fetch paper failed: ${err?.message ?? err}`);
        }
    }

    return (
        <div style={{ maxWidth: 980, margin: "0 auto", padding: "1.5rem" }}>
            <h1 style={{ fontSize: 28, fontWeight: 800, marginBottom: 16 }}>Generate Full Paper</h1>

            {/* Exam board */}
            <div style={{ marginBottom: 14 }}>
                <div style={{ fontWeight: 700, marginBottom: 8 }}>Exam board</div>
                <div style={{ display: "flex", gap: 8 }}>
                    {EXAM_BOARDS.map((b) => (
                        <button
                            key={b}
                            onClick={() => setBoard(b)}
                            style={{
                                padding: "0.5rem 0.9rem",
                                borderRadius: 8,
                                border: "1px solid #ddd",
                                background: board === b ? "#111" : "white",
                                color: board === b ? "white" : "#111",
                                cursor: "pointer",
                            }}
                        >
                            {b}
                        </button>
                    ))}
                </div>
            </div>

            {/* Grade + question count */}
            <div style={{ display: "flex", gap: 24, marginBottom: 16 }}>
                <div>
                    <div style={{ fontWeight: 700, marginBottom: 8 }}>Grade (9–1)</div>
                    <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                        {[9, 8, 7, 6, 5, 4, 3, 2, 1].map((g) => (
                            <button
                                key={g}
                                onClick={() => setGrade(g)}
                                style={{
                                    width: 34,
                                    height: 34,
                                    borderRadius: 8,
                                    border: "1px solid #ddd",
                                    background: grade === g ? "#111" : "white",
                                    color: grade === g ? "white" : "#111",
                                    cursor: "pointer",
                                }}
                            >
                                {g}
                            </button>
                        ))}
                    </div>
                </div>

                <div>
                    <div style={{ fontWeight: 700, marginBottom: 8 }}>Questions</div>
                    <input
                        type="number"
                        min={1}
                        max={60}
                        value={numQuestions}
                        onChange={(e) => setNumQuestions(parseInt(e.target.value || "0", 10))}
                        style={{ width: 90, padding: "0.5rem 0.7rem", border: "1px solid #ddd", borderRadius: 8 }}
                    />
                </div>
            </div>

            {/* Topics */}
            <div style={{ fontWeight: 700, marginBottom: 8 }}>Topics</div>
            <button
                onClick={() => setSelectedTopics([])}
                style={{
                    padding: "0.35rem 0.7rem",
                    border: "1px solid #ddd",
                    borderRadius: 8,
                    background: selectedTopics.length === 0 ? "#111" : "white",
                    color: selectedTopics.length === 0 ? "white" : "#111",
                    cursor: "pointer",
                    marginBottom: 10,
                }}
            >
                Mixed topics
            </button>

            <div
                style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(3, minmax(220px, 1fr))",
                    gap: 14,
                    marginBottom: 12,
                }}
            >
                {Object.entries(TOPIC_GROUPS).map(([group, codes]) => (
                    <div key={group}>
                        <div style={{ fontWeight: 700, marginBottom: 6 }}>{group}</div>
                        {codes.map((c) => (
                            <label key={c} style={{ display: "block", marginBottom: 6 }}>
                                <input
                                    type="checkbox"
                                    checked={selectedTopics.includes(c)}
                                    onChange={() => toggleTopic(c)}
                                    style={{ marginRight: 8 }}
                                />
                                {c}
                            </label>
                        ))}
                    </div>
                ))}
            </div>

            <label style={{ display: "block", margin: "8px 0 16px" }}>
                <input
                    type="checkbox"
                    checked={includeSolutions}
                    onChange={(e) => setIncludeSolutions(e.target.checked)}
                    style={{ marginRight: 8 }}
                />
                Include worked solutions
            </label>

            <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
                <button
                    onClick={onGenerate}
                    disabled={loading}
                    style={{
                        padding: "0.6rem 1rem",
                        borderRadius: 8,
                        border: "1px solid #111",
                        background: "#111",
                        color: "white",
                        cursor: "pointer",
                        minWidth: 150,
                    }}
                >
                    {loading ? "Generating..." : "Generate Paper"}
                </button>

                <button
                    onClick={onDownloadPdf}
                    disabled={!paperId || downloading}
                    style={{
                        padding: "0.6rem 1rem",
                        borderRadius: 8,
                        border: "1px solid #ddd",
                        background: paperId ? "white" : "#f2f2f2",
                        color: "#111",
                        cursor: paperId ? "pointer" : "not-allowed",
                    }}
                >
                    {downloading ? "Preparing PDF…" : "Download PDF"}
                </button>

                <button
                    onClick={refreshJson}
                    disabled={!paperId}
                    style={{
                        padding: "0.6rem 1rem",
                        borderRadius: 8,
                        border: "1px solid #ddd",
                        background: paperId ? "white" : "#f2f2f2",
                        color: "#111",
                        cursor: paperId ? "pointer" : "not-allowed",
                    }}
                >
                    Refresh JSON
                </button>
            </div>

            {/* JSON preview */}
            <div style={{ marginTop: 18 }}>
                {paperJSON ? (
                    <>
                        <div style={{ fontWeight: 700, marginBottom: 8 }}>Paper generated:</div>
                        <pre
                            style={{
                                whiteSpace: "pre-wrap",
                                wordBreak: "break-word",
                                fontSize: 13,
                                border: "1px solid #eee",
                                background: "#fafafa",
                                padding: 12,
                                borderRadius: 8,
                            }}
                        >
                            {JSON.stringify(paperJSON, null, 2)}
                        </pre>
                    </>
                ) : (
                    <p style={{ color: "#777" }}>
                        Configure options above and click <b>Generate Paper</b>
                    </p>
                )}
            </div>
        </div>
    );
}


