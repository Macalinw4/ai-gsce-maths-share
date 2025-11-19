// frontend/components/QuestionBlock.tsx
import React from "react";

type Question = {
    number: number;
    text: string;
    marks?: number;
};

export default function QuestionBlock({ q }: { q: Question }) {
    return (
        <div style={{ margin: "16px 0" }}>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
                <strong>
                    {q.number}. {q.text}
                </strong>
                {typeof q.marks === "number" && (
                    <em style={{ opacity: 0.7 }}>(Total {q.marks} mark(s))</em>
                )}
            </div>
            <div
                style={{
                    borderTop: "1px solid #bbb",
                    marginTop: 8,
                    height: 80,
                    opacity: 0.7,
                }}
            />
        </div>
    );
}
