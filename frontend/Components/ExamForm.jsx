"use client";

import React, { useMemo, useState } from "react";
import api from "@/lib/api"; // ensure this path matches your project

// Matches your seed keys in seed_aqa.py
const TOPIC_OPTIONS = [
    { key: "number_fractions", label: "Fractions & Decimals" },
    { key: "number_percentages", label: "Percentages" },
    { key: "algebra_equations", label: "Linear Equations" },
    { key: "algebra_factorising", label: "Factorising" },
    { key: "algebra_indices_surds", label: "Indices & Surds" },
    { key: "ratio_proportion", label: "Ratio & Proportion" },
    { key: "geometry_shapes", label: "Area & Perimeter" },
    { key: "geometry_pythagoras", label: "Pythagoras" },
    { key: "geometry_angles", label: "Angles" },
    { key: "probability_basic", label: "Basic Probability" },
    { key: "statistics_averages", label: "Averages & Range" },
    { key: "sequences", label: "Sequences (nth term)" },
];

export default function ExamForm() {
    // Default to AQA because your DB seed is AQA-only right now
    const [board, setBoard] = useState("AQA");
    const [grade, setGrade] = useState(7);
    const [numQuestions, setNumQuestions] = useState(20);
    const [includeSolutions, setIncludeSolutions] = useState(false);
    const [topics, setTopics] = useState([]);
    const [loading, setLoading] = useState(false);
    const [paperId, setPaperId] = useState(null);
    const [error, setError] = useState("");

    // Simple validation
    const validationError = useMemo(() => {
        if (grade < 1 || grade > 9) return "Grade must be between 1 and 9.";
        if (numQuestions < 1 || numQuestions > 50) return "Questions must be between 1 and 50.";
        if (topics.length === 0) return "Choose at least one topic.";
        return "";
    }, [grade, numQuestions, topics]);

    const toggleTopic = (t) => {
        setTopics((prev) => (prev.includes(t) ? prev.filter((x) => x !== t) : [...prev, t]));
    };

    const selectAll = () => setTopics(TOPIC_OPTIONS.map((t) => t.key));
    const clearAll = () => setTopics([]);

    const generate = async () => {
        setLoading(true);
        setError("");
        setPaperId(null);
        try {
            // Payload matches your existing API call shape
            const res = await api.post("/paper/generate", {
                examBoard: board,
                grade,
                numQuestions,
                topics, // <-- now using your seed keys e.g. "number_fractions"
                includeSolutions,
            });
            setPaperId(res?.data?.paper_id || res?.data?.id || null);
            if (!res?.data?.paper_id && !res?.data?.id) {
                setError("Paper generated but no ID returned.");
            }
        } catch (e) {
            console.error(e);
            const serverMsg =
                e?.response?.data?.message ||
                e?.response?.data?.error ||
                e?.message ||
                "Failed to generate paper.";
            setError(serverMsg);
        } finally {
            setLoading(false);
        }
    };

    const download = async () => {
        if (!paperId) return;
        try {
            const res = await api.get(`/paper/${paperId}/pdf`, { responseType: "blob" });
            // Try to pull filename from headers; fallback to a sensible default
            let filename = "paper.pdf";
            const cd = res.headers?.["content-disposition"];
            if (cd) {
                const match = /filename\*?=([^;]+)/i.exec(cd);
                if (match && match[1]) {
                    filename = decodeURIComponent(match[1].replace(/UTF-8''/i, "").trim().replace(/(^"|"$)/g, ""));
                } else {
                    const simple = /filename="?([^"]+)"?/i.exec(cd);
                    if (simple && simple[1]) filename = simple[1];
                }
            }
            const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
            const a = document.createElement("a");
            a.href = url;
            a.download = filename;
            a.click();
            window.URL.revokeObjectURL(url);
        } catch (e) {
            console.error(e);
            setError("PDF download failed.");
        }
    };

    return (
        <div style={{ maxWidth: 900, margin: "0 auto", padding: 24 }}>
            <h1 style={{ margin: 0 }}>Maliks Maths — Paper Generator</h1>
            <p style={{ marginTop: 8, color: "#555" }}>
                Choose board, grade, topics and generate a custom paper. Then download the PDF.
            </p>

            {/* Exam Board */}
            <div style={{ marginTop: 16 }}>
                <label style={{ fontWeight: 600, marginRight: 12 }}>Exam board:</label>
                {["AQA", "EDEXCEL", "OCR"].map((b) => (
                    <button
                        key={b}
                        onClick={() => setBoard(b)}
                        style={{
                            marginRight: 8,
                            padding: "6px 10px",
                            borderRadius: 6,
                            border: board === b ? "2px solid #111" : "1px solid #ccc",
                            background: board === b ? "#111" : "#fff",
                            color: board === b ? "#fff" : "#111",
                            cursor: "pointer",
                        }}
                    >
                        {b}
                    </button>
                ))}
            </div>

            {/* Grade + Questions + Solutions */}
            <div style={{ display: "flex", gap: 16, marginTop: 16, flexWrap: "wrap" }}>
                <label>
                    <div style={{ fontWeight: 600 }}>Grade (1–9)</div>
                    <input
                        type="number"
                        min={1}
                        max={9}
                        value={grade}
                        onChange={(e) => setGrade(Number(e.target.value))}
                        style={{ width: 90, padding: 6, borderRadius: 6, border: "1px solid #ccc" }}
                    />
                </label>

                <label>
                    <div style={{ fontWeight: 600 }}>Questions</div>
                    <input
                        type="number"
                        min={1}
                        max={50}
                        value={numQuestions}
                        onChange={(e) => setNumQuestions(Number(e.target.value))}
                        style={{ width: 110, padding: 6, borderRadius: 6, border: "1px solid #ccc" }}
                    />
                </label>

                <label style={{ display: "flex", alignItems: "flex-end", gap: 8 }}>
                    <input
                        type="checkbox"
                        checked={includeSolutions}
                        onChange={(e) => setIncludeSolutions(e.target.checked)}
                    />
                    Include solutions
                </label>
            </div>

            {/* Topics */}
            <div style={{ marginTop: 16 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 8 }}>
                    <div style={{ fontWeight: 600 }}>Topics</div>
                    <button
                        onClick={selectAll}
                        style={{
                            padding: "4px 10px",
                            borderRadius: 16,
                            border: "1px solid #ccc",
                            background: "#fff",
                            cursor: "pointer",
                        }}
                    >
                        Select all
                    </button>
                    <button
                        onClick={clearAll}
                        style={{
                            padding: "4px 10px",
                            borderRadius: 16,
                            border: "1px solid #ccc",
                            background: "#fff",
                            cursor: "pointer",
                        }}
                    >
                        Clear
                    </button>
                    <span style={{ color: "#666", fontSize: 13 }}>
                        {topics.length} selected
                    </span>
                </div>

                <div style={{ display: "flex", flexWrap: "wrap" }}>
                    {TOPIC_OPTIONS.map((t) => {
                        const active = topics.includes(t.key);
                        return (
                            <button
                                key={t.key}
                                onClick={() => toggleTopic(t.key)}
                                style={{
                                    marginRight: 8,
                                    marginBottom: 8,
                                    padding: "6px 10px",
                                    borderRadius: 16,
                                    border: active ? "2px solid #111" : "1px solid #ccc",
                                    background: active ? "#f0f0f0" : "#fff",
                                    cursor: "pointer",
                                }}
                                title={t.key}
                            >
                                {t.label}
                            </button>
                        );
                    })}
                </div>
            </div>

            {/* Actions */}
            <div style={{ display: "flex", gap: 12, marginTop: 20, flexWrap: "wrap" }}>
                <button
                    onClick={generate}
                    disabled={loading || !!validationError}
                    style={{
                        padding: "10px 14px",
                        borderRadius: 8,
                        background: loading || validationError ? "#aaa" : "#111",
                        color: "#fff",
                        border: "none",
                        cursor: loading || validationError ? "not-allowed" : "pointer",
                    }}
                >
                    {loading ? "Generating…" : "Generate Paper"}
                </button>

                <button
                    onClick={download}
                    disabled={!paperId}
                    style={{
                        padding: "10px 14px",
                        borderRadius: 8,
                        background: paperId ? "#0a7" : "#aaa",
                        color: "#fff",
                        border: "none",
                        cursor: paperId ? "pointer" : "not-allowed",
                    }}
                >
                    Download PDF
                </button>
            </div>

            {/* Status */}
            {validationError && (
                <p style={{ marginTop: 12, color: "crimson" }}>{validationError}</p>
            )}
            {paperId && (
                <p style={{ marginTop: 12 }}>
                    Ready. Paper ID: <code>{paperId}</code>
                </p>
            )}
            {error && (
                <p style={{ marginTop: 12, color: "crimson" }}>
                    {error}
                </p>
            )}
        </div>
    );
}

