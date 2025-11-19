"use client";
import React from "react";

type TopicPickerProps = {
  topics: string[];
  onSelect: (topic: string) => void;
};

export default function TopicPicker({ topics, onSelect }: TopicPickerProps) {
  return (
    <div className="grid grid-cols-2 gap-3">
      {topics.map((t) => (
        <button
          key={t}
          onClick={() => onSelect(t)}
          className="px-3 py-2 border rounded hover:bg-gray-100 transition"
        >
          {t}
        </button>
      ))}
    </div>
  );
}
