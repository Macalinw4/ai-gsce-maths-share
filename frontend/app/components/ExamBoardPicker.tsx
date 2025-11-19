"use client";
import { useEffect } from "react";

const BOARDS = [
    { code: "edexcel", label: "Edexcel" },
    { code: "aqa", label: "AQA" },
    { code: "ocr", label: "OCR" },
];

export default function ExamBoardPicker({
    value,
    onChange,
}: {
    value: string | null;
    onChange: (v: string) => void;
}) {
    // restore on mount
    useEffect(() => {
        const saved = localStorage.getItem("exam_board");
        if (!value && saved) onChange(saved);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    function pick(v: string) {
        localStorage.setItem("exam_board", v);
        onChange(v);
    }

    return (
        <div
            style={{
                display: "flex",
                gap: 8,
                flexWrap: "wrap",
                justifyContent: "center",
                marginBottom: 12,
            }}
        >
            {BOARDS.map((b) => (
                <button
                    key={b.code}
                    onClick={() => pick(b.code)}
                    style={{
                        padding: "0.5rem 0.8rem",
                        borderRadius: 8,
                        border: value === b.code ? "2px solid #111" : "1px solid #ddd",
                        background: value === b.code ? "#111" : "#fff",
                        color: value === b.code ? "#fff" : "#111",
                        cursor: "pointer",
                        minWidth: 110,
                    }}
                >
                    {b.label}
                </button>
            ))}
        </div>
    );
}
