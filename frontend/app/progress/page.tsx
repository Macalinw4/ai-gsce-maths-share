"use client";
import { useEffect, useState } from "react";

type LogItem = {
    topic: string;
    correct: boolean;
    ts: number;
    grade?: string | null;
    examBoard?: string | null;
};

export default function ProgressPage() {
    const [rows, setRows] = useState<LogItem[]>([]);

    useEffect(() => {
        const raw = JSON.parse(localStorage.getItem("attempt_log") || "[]");
        setRows(raw);
    }, []);

    const byTopic: Record<string, { total: number; correct: number }> = {};
    rows.forEach((r) => {
        byTopic[r.topic] ||= { total: 0, correct: 0 };
        byTopic[r.topic].total++;
        if (r.correct) byTopic[r.topic].correct++;
    });

    const summary = Object.entries(byTopic).map(([topic, s]) => ({
        topic,
        total: s.total,
        correct: s.correct,
        pct: Math.round((s.correct / s.total) * 100),
    }));

    return (
        <div style={{ maxWidth: 800, margin: "0 auto", padding: "1.5rem" }}>
            <h1 style={{ fontWeight: 800, fontSize: 28, marginBottom: 12 }}>
                Your Progress
            </h1>
            {summary.length === 0 ? (
                <p>Try answering some questions first!</p>
            ) : (
                <table style={{ width: "100%", borderCollapse: "collapse" }}>
                    <thead>
                        <tr>
                            <th style={{ textAlign: "left", borderBottom: "1px solid #ddd", padding: 8 }}>Topic</th>
                            <th style={{ textAlign: "right", borderBottom: "1px solid #ddd", padding: 8 }}>Attempts</th>
                            <th style={{ textAlign: "right", borderBottom: "1px solid #ddd", padding: 8 }}>Correct</th>
                            <th style={{ textAlign: "right", borderBottom: "1px solid #ddd", padding: 8 }}>Accuracy</th>
                        </tr>
                    </thead>
                    <tbody>
                        {summary.map((r) => (
                            <tr key={r.topic}>
                                <td style={{ padding: 8 }}>{r.topic}</td>
                                <td style={{ padding: 8, textAlign: "right" }}>{r.total}</td>
                                <td style={{ padding: 8, textAlign: "right" }}>{r.correct}</td>
                                <td style={{ padding: 8, textAlign: "right" }}>{r.pct}%</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}
