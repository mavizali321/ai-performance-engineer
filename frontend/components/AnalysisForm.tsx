"use client";

import { useState, type FormEvent } from "react";
import type { AnalysisRequest } from "../lib/api";

type SourceMode = "url" | "code";

interface AnalysisFormProps {
  onSubmit: (request: AnalysisRequest) => void;
  isSubmitting: boolean;
}

export default function AnalysisForm({ onSubmit, isSubmitting }: AnalysisFormProps) {
  const [mode, setMode] = useState<SourceMode>("url");
  const [url, setUrl] = useState("");
  const [code, setCode] = useState("");
  const [language, setLanguage] = useState("python");
  const [goal, setGoal] = useState("");

  const sourceValue = mode === "url" ? url : code;
  const canSubmit = sourceValue.trim().length > 0 && language.trim().length > 0 && !isSubmitting;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canSubmit) return;

    onSubmit({
      language,
      goal: goal.trim() || undefined,
      ...(mode === "url" ? { url: url.trim() } : { code }),
    });
  }

  return (
    <form onSubmit={handleSubmit} className="form">
      <div className="mode-toggle" role="radiogroup" aria-label="Source type">
        <label className={`mode-option${mode === "url" ? " mode-option--active" : ""}`}>
          <input
            type="radio"
            name="mode"
            value="url"
            checked={mode === "url"}
            onChange={() => setMode("url")}
          />
          Analyze from URL
        </label>
        <label className={`mode-option${mode === "code" ? " mode-option--active" : ""}`}>
          <input
            type="radio"
            name="mode"
            value="code"
            checked={mode === "code"}
            onChange={() => setMode("code")}
          />
          Paste code
        </label>
      </div>

      <label htmlFor="language">Language</label>
      <input
        id="language"
        value={language}
        onChange={(e) => setLanguage(e.target.value)}
        required
      />

      <label htmlFor="goal">Goal (optional)</label>
      <input
        id="goal"
        value={goal}
        onChange={(e) => setGoal(e.target.value)}
        placeholder="e.g. reduce memory usage"
      />

      {mode === "url" ? (
        <>
          <label htmlFor="url">Source URL</label>
          <input
            id="url"
            type="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://raw.githubusercontent.com/.../file.py"
            required
          />
        </>
      ) : (
        <>
          <label htmlFor="code">Code</label>
          <textarea
            id="code"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            rows={14}
            required
          />
        </>
      )}

      <button type="submit" disabled={!canSubmit}>
        {isSubmitting ? "Analyzing..." : "Analyze"}
      </button>
    </form>
  );
}
