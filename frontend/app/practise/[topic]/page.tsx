"use client";

import { useEffect, useState } from "react";
import { apiGenerate, apiCheck } from "../../../utils/api";
import Link from "next/link";

export default function Practice({ params }: { params: { topic: string } }) {
    const topic = decodeURIComponent(params.topic);

    const [loading, setLoading] = useState(false);
    const [qid, setQid] = useState<string | null>(null);
    const [display, setDisplay] = useState<string>("");
    const [steps, setSteps] = useState<string[]>([]);
    const [marks, setMarks] = useState<number>(0);
    const [hints, setHints] = useState<string[]>([]);
    const [mistakes, setMistakes] = useState<string[]>([]);
    const [answer, setAnswer] = useState("");
    const [result, setResult] = useState<null | { correct: boolean; expected: string | number }>(null);
    const [error, setError] = useState<string | null>(null);

    async function loadQuestion() {
        setLoading(true);
        setError(null);
        setResult(null);
        try {
            const q = await apiGenerate(topic, "easy");
            setQid(q.qid);
            setDisplay(q.display);
            setSteps(q.steps || []);
            setMarks(q.marks ?? 0);
            setHints(q.hints ?? []);
            setMistakes(q.mistakes ?? []);
            setAnswer("");
        } catch (e: any) {
            setError(e.message || "Failed to generate question");
        } finally {
            setLoading(false);
        }
    }

    async function submit() {
        if (!qid) return;
        setLoading(true);
        setError(null);
        try {
            const r = await apiCheck(qid, answer.trim());
            setResult({ correct: r.correct, expected: r.expected });
        } catch (e: any) {
            setError(e.message || "Failed to check answer");
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadQuestion();
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [topic]);

    return (
        <div>
            <p><Link href="/">← Back to topics</Link></p>
            <h2 style={{ marginBottom: 8 }}>{topic}</h2>

            {error && (
                <div style={{ background: "#ffecec", border: "1px solid #f5a8a8", padding: 10, borderRadius: 6 }}>
                    {error}
                </div>
            )}

            <div style={{ border: "1px solid #eee", borderRadius: 8, padding: 16, marginTop: 12 }}>
                <div style={{ fontSize: 18, marginBottom: 8 }}>
                    <strong>Q:</strong> {display || "…"}
                </div>
                <div style={{ color: "#555", marginBottom: 8 }}>Marks: {marks}</div>

                <label style={{ display: "block", marginBottom: 8 }}>
                    Your answer:
                    <input
                        value={answer}
                        onChange={(e) => setAnswer(e.target.value)}
                        style={{ display: "block", width: "100%", marginTop: 6, padding: 8 }}
                        placeholder="e.g. x = 5 or 7/3"
                    />
                </label>

                <div style={{ display: "flex", gap: 10 }}>
                    <button onClick={submit} disabled={!qid || loading} style={{ padding: "8px 12px" }}>
                        {loading ? "Checking…" : "Check"}
                    </button>
                    <button onClick={loadQuestion} disabled={loading} style={{ padding: "8px 12px" }}>
                        New Question
                    </button>
                </div>

                {result && (
                    <div
                        style={{
                            marginTop: 10,
                            padding: 10,
                            borderRadius: 6,
                            background: result.correct ? "#eaffea" : "#fff7e6",
                        }}
                    >
                        {result.correct ? "✅ Correct!" : `❌ Incorrect. Expected: ${String(result.expected)}`}
                    </div>
                )}
            </div>

            {!!hints.length && (
                <section style={{ marginTop: 18 }}>
                    <h3>Hints</h3>
                    <ul>{hints.map((h, i) => <li key={i}>{h}</li>)}</ul>
                </section>
            )}

            {!!steps.length && (
                <section style={{ marginTop: 18 }}>
                    <h3>Teacher steps</h3>
                    <ol>{steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
                </section>
            )}

            {!!mistakes.length && (
                <section style={{ marginTop: 18 }}>
                    <h3>Common mistakes</h3>
                    <ul>{mistakes.map((m, i) => <li key={i}>{m}</li>)}</ul>
                </section>
            )}
        </div>
    );
}
