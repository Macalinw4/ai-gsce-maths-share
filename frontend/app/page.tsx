"use client";

import { useState } from "react";
import api from "../lib/api"; // adjust path if needed

type Question = {
  qid: string;
  topic: string;
  marks: number;
  prompt: string;
  steps?: string[];
  final_answer?: string;
};

type PaperMeta = {
  examBoard: string;
  grade: string;
  numQuestions: number;
  selectedTopics: string[];
  includeSolutions: boolean;
  generatedAt: string;
};

type Paper = {
  paper_id: string;
  meta: PaperMeta;
  questions: Question[];
};

const examBoards = ["AQA", "EDEXCEL", "OCR"];

export default function HomePage() {
  const [board, setBoard] = useState<string>("AQA");
  const [grade, setGrade] = useState<string>("5");
  const [numQuestions, setNumQuestions] = useState<number>(10);
  const [selectedTopics, setSelectedTopics] = useState<string[]>([]);
  const [includeSolutions, setIncludeSolutions] = useState<boolean>(true);

  const [paper, setPaper] = useState<Paper | null>(null);
  const [lastPaperId, setLastPaperId] = useState<string | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const topicChips = [
    "Percentages",
    "Linear Equations",
    "Pythagoras",
    "Averages & Range",
  ];

  function toggleTopic(topic: string) {
    setSelectedTopics((prev) =>
      prev.includes(topic) ? prev.filter((t) => t !== topic) : [...prev, topic]
    );
  }

  async function handleGenerate() {
    setError(null);
    setLoading(true);
    setPaper(null);

    try {
      const payload = {
        examBoard: board,
        grade,
        numQuestions,
        selectedTopics, // e.g. ["Percentages"]
        includeSolutions,
      };

      // 1) ask backend to generate a paper
      const genRes = await api.post("/paper/generate", payload);
      const paperId = genRes.data.paper_id as string;
      setLastPaperId(paperId);

      // 2) fetch the full paper JSON so we can show it on screen
      const paperRes = await api.get<Paper>(`/paper/${paperId}`);
      setPaper(paperRes.data);
    } catch (err: any) {
      console.error(err);
      setError("Something went wrong generating your paper.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDownloadPdf() {
    if (!lastPaperId) return;
    const url = `${process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8012"}/paper/${lastPaperId}/pdf`;
    window.open(url, "_blank");
  }

  return (
    <main style={{ maxWidth: 900, margin: "2rem auto", padding: "0 1rem" }}>
      <h1>Malik Maths – Paper Builder</h1>

      {/* --- form --- */}
      <section
        style={{
          marginTop: "1.5rem",
          padding: "1rem",
          border: "1px solid #ddd",
          borderRadius: 8,
        }}
      >
        <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
          {/* Board */}
          <div>
            <label>Exam board</label>
            <br />
            <select
              value={board}
              onChange={(e) => setBoard(e.target.value)}
            >
              {examBoards.map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          {/* Grade */}
          <div>
            <label>Target grade</label>
            <br />
            <select
              value={grade}
              onChange={(e) => setGrade(e.target.value)}
            >
              {Array.from({ length: 9 }, (_, i) => String(i + 1)).map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
          </div>

          {/* num questions */}
          <div>
            <label>No. of questions</label>
            <br />
            <input
              type="number"
              min={1}
              max={60}
              value={numQuestions}
              onChange={(e) => setNumQuestions(Number(e.target.value))}
            />
          </div>

          {/* include solutions */}
          <div style={{ alignSelf: "flex-end" }}>
            <label>
              <input
                type="checkbox"
                checked={includeSolutions}
                onChange={(e) => setIncludeSolutions(e.target.checked)}
              />{" "}
              Include solutions in PDF
            </label>
          </div>
        </div>

        {/* Topic chips */}
        <div style={{ marginTop: "1rem" }}>
          <p>Topics:</p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
            {topicChips.map((topic) => {
              const active = selectedTopics.includes(topic);
              return (
                <button
                  key={topic}
                  type="button"
                  onClick={() => toggleTopic(topic)}
                  style={{
                    padding: "0.4rem 0.8rem",
                    borderRadius: 999,
                    border: "1px solid",
                    borderColor: active ? "#2563eb" : "#ccc",
                    background: active ? "#2563eb" : "#f9fafb",
                    color: active ? "#fff" : "#111827",
                    cursor: "pointer",
                    fontSize: "0.9rem",
                  }}
                >
                  {topic}
                </button>
              );
            })}
          </div>
        </div>

        {/* Buttons */}
        <div style={{ marginTop: "1rem", display: "flex", gap: "0.5rem" }}>
          <button
            type="button"
            onClick={handleGenerate}
            disabled={loading}
          >
            {loading ? "Generating…" : "Generate paper"}
          </button>

          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={!lastPaperId}
          >
            Download PDF
          </button>
        </div>

        {error && (
          <p style={{ color: "red", marginTop: "0.5rem" }}>{error}</p>
        )}
      </section>

      {/* --- paper preview --- */}
      {paper && (
        <section style={{ marginTop: "2rem" }}>
          <h2>Preview questions</h2>
          <p>
            {paper.meta.examBoard} GCSE, grade {paper.meta.grade} –{" "}
            {paper.meta.numQuestions} questions
          </p>
          <QuestionList questions={paper.questions} />
        </section>
      )}
    </main>
  );
}

function QuestionList({ questions }: { questions: Question[] }) {
  const [openSteps, setOpenSteps] = useState<Record<string, boolean>>({});
  const [openAnswers, setOpenAnswers] = useState<Record<string, boolean>>({});

  return (
    <div style={{ marginTop: "1rem" }}>
      {questions.map((q, i) => {
        const showSteps = openSteps[q.qid] ?? false;
        const showAnswer = openAnswers[q.qid] ?? false;

        return (
          <div
            key={q.qid}
            style={{
              border: "1px solid #e5e7eb",
              borderRadius: 8,
              padding: "1rem",
              marginBottom: "0.75rem",
            }}
          >
            <p>
              <strong>
                Q{i + 1} ({q.marks} mark{q.marks === 1 ? "" : "s"})
              </strong>
            </p>
            <p style={{ marginTop: "0.35rem" }}>{q.prompt}</p>

            <div style={{ marginTop: "0.5rem", display: "flex", gap: "0.5rem" }}>
              <button
                type="button"
                onClick={() =>
                  setOpenSteps((prev) => ({
                    ...prev,
                    [q.qid]: !showSteps,
                  }))
                }
              >
                {showSteps ? "Hide steps" : "Show steps"}
              </button>
              <button
                type="button"
                onClick={() =>
                  setOpenAnswers((prev) => ({
                    ...prev,
                    [q.qid]: !showAnswer,
                  }))
                }
              >
                {showAnswer ? "Hide answer" : "Show answer"}
              </button>
            </div>

            {showSteps && (
              <ul style={{ marginTop: "0.5rem" }}>
                {q.steps && q.steps.length > 0 ? (
                  q.steps.map((step, idx) => <li key={idx}>{step}</li>)
                ) : (
                  <li>No working stored for this question yet.</li>
                )}
              </ul>
            )}

            {showAnswer && (
              <p style={{ marginTop: "0.5rem" }}>
                <strong>Answer:</strong>{" "}
                {q.final_answer ?? "Not stored in bank yet."}
              </p>
            )}
          </div>
        );
      })}
    </div>
  );
}
