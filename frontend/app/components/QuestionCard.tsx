"use client";
import React from "react";

type QuestionCardProps = {
  topic: string;
};

export default function QuestionCard({ topic }: QuestionCardProps) {
  if (!topic) return <p className="text-gray-500">Select a topic to begin.</p>;

  return (
    <div className="mt-6 border p-4 rounded bg-white shadow-sm">
      <h2 className="text-lg font-semibold mb-2">{topic}</h2>
      <p>This is a sample question area for {topic}.</p>
    </div>
  );
}
