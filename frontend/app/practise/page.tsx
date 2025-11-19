"use client";

import { useEffect, useState } from "react";
import api from "../../lib/api"; // adjust path if needed

type Question = {
    qid: string;
    topic: string;
    marks: number;
    prompt: string;
    steps?: string[];
    final_answer?: string;
};

type TopicOption = {
    key: string;  // e.g. "number.percent_of_amount"
    name: string; // e.g. "Percentages"
};

export default function PracticePage() {
    const [topics, setTopics] = useState<TopicOption[]>([]);
    const [selectedTopic, setSelectedTopic] = useState<string>("");
    const [count, setCount] = useState<number>(5);

    const [questions, setQuestions] = useState<Question[]>([]);
    const [currentIndex, setCurrentIndex] = useState<number>(0);

    const [showSteps, setShowSteps] = useState<boolean>(false);
    const [showAnswer, setShowAnswer] = useState<boolean>(false);

    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    // Load topics from backend
    useEffect(() => {
        async function loadTopics() {
            try {
                const res = await api.get<{ topics: TopicOption[] }>("/topics/list");
                setTopics(res.data.topics);
                if (res.data.topics.length > 0) {
                    setSelectedTopic(res.data.topics[0].key);
                }
            } catch (err: any) {
                console.error(err);
                setError("Unable to load topics.");
            }
        }
        loadTopics();
    }, []);

    async function handleStartPractice() {
        if (!selectedTopic) return;
        setError(null);
        setLoading(true);
        setShowSteps(false);
        setShowAnswer(false);

        try {
            const payload = {
                topic: selectedTopic, // send the code like "number.percent_of_amount"
                count,
            };
            const res = await api.post<{ items: Question[] }>("/practice/generate", payload);
            const qs = res.data.items;
            setQuestions(qs);
            setCurrentIndex(0);
        } catch (err: any) {
            console.error(err);
            setError("Could not generate practice questions.");
        } finally {
            setLoading(false);
        }
    }

    function currentQuestion(): Question | null {
        if (currentIndex < 0 || currentIndex >= questions.length) return null;
        return questions[currentIndex];
    }

    function goNext() {
        if (currentIndex < questions.length - 1) {
            setCurrentIndex((i) => i + 1);
            setShowSteps(false);
            setShowAnswer(false);
        }
    }

    function goPrev() {
        if (currentIndex > 0) {
            setCurrentIndex((i) => i - 1);
            setShowSteps(false);
            setShowAnswer(false);
        }
    }

    return (
        <main style={{ maxWidth: 800, margin: "2rem auto", padding: "0 1rem" }}>
            <h1>Malik Maths – Practice Mode</h1>
            <p style={{ marginTop: "0.5rem" }}>
                Choose a topic and we&apos;ll generate a stream of questions you can work through,
                with steps and answers revealed on demand.
            </p>

            {/* Controls */}
            <section
                style={{
                    marginTop: "1.5rem",
                    padding: "1rem",
                    border: "1px solid #ddd",
                    borderRadius: 8,
                }}
            >
                <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
                    <div>
                        <label>Topic</label>
                        <br />
                        <select
                            value={selectedTopic}
                            onChange={(e) => setSelectedTopic(e.target.value)}
                        >
                            {topics.map((t) => (
                                <option key={t.key} value={t.key}>
                                    {t.name}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div>
                        <label>Number of questions</label>
                        <br />
                        <input
                            type="number"
                            min={1}
                            max={20}
                            value={count}
                            onChange={(e) => setCount(Number(e.target.value))}
                        />
                    </div>
                </div>

                <div style={{ marginTop: "1rem" }}>
                    <button
                        type="button"
                        onClick={handleStartPractice}
                        disabled={loading || !selectedTopic}
                    >
                        {loading ? "Generating…" : "Start practice"}
                    </button>
                </div>

                {error && (
                    <p style={{ color: "red", marginTop: "0.5rem" }}>{error}</p>
                )}
            </section>

            {/* Current question */}
            <section style={{ marginTop: "2rem" }}>
                {questions.length === 0 && !loading && (
                    <p>No questions yet. Choose a topic and click Start practice.</p>
                )}

                {currentQuestion() && (
                    <div
                        style={{
                            border: "1px solid #e5e7eb",
                            padding: "1rem",
                            borderRadius: 8,
                        }}
                    >
                        <p>
                            Question {currentIndex + 1} of {questions.length}
                        </p>
                        <p style={{ marginTop: "0.5rem" }}>
                            <strong>({currentQuestion()!.marks} mark{currentQuestion()!.marks === 1 ? "" : "s"})</strong>
                        </p>
                        <p style={{ marginTop: "0.5rem" }}>{currentQuestion()!.prompt}</p>

                        <div style={{ marginTop: "0.75rem", display: "flex", gap: "0.5rem" }}>
                            <button
                                type="button"
                                onClick={() => setShowSteps((prev) => !prev)}
                            >
                                {showSteps ? "Hide steps" : "Show steps"}
                            </button>
                            <button
                                type="button"
                                onClick={() => setShowAnswer((prev) => !prev)}
                            >
                                {showAnswer ? "Hide answer" : "Show answer"}
                            </button>
                        </div>

                        {showSteps && (
                            <ul style={{ marginTop: "0.75rem" }}>
                                {currentQuestion()!.steps && currentQuestion()!.steps!.length > 0 ? (
                                    currentQuestion()!.steps!.map((s, idx) => <li key={idx}>{s}</li>)
                                ) : (
                                    <li>No worked steps stored yet.</li>
                                )}
                            </ul>
                        )}

                        {showAnswer && (
                            <p style={{ marginTop: "0.75rem" }}>
                                <strong>Answer:</strong>{" "}
                                {currentQuestion()!.final_answer ?? "Not stored yet."}
                            </p>
                        )}

                        {/* Navigation */}
                        <div
                            style={{
                                marginTop: "1rem",
                                display: "flex",
                                justifyContent: "space-between",
                            }}
                        >
                            <button
                                type="button"
                                onClick={goPrev}
                                disabled={currentIndex === 0}
                            >
                                Previous
                            </button>
                            <button
                                type="button"
                                onClick={goNext}
                                disabled={currentIndex === questions.length - 1}
                            >
                                Next
                            </button>
                        </div>
                    </div>
                )}
            </section>
        </main>
    );
}
