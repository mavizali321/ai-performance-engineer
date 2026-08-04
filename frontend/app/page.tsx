"use client";

import { useState, type FormEvent } from "react";
import { analyzeCode, type AnalysisResult } from "../lib/api";

export default function HomePage() {
  const [code, setCode] = useState("");
  const [language, setLanguage] = useState("python");
  const [goal, setGoal] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const analysis = await analyzeCode({ code, language, goal: goal || undefined });
      setResult(analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <h1>AI Performance Engineer</h1>
      <p>Paste code and get AI-generated performance bottlenecks and recommendations.</p>

      <form onSubmit={handleSubmit} className="form">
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

        <label htmlFor="code">Code</label>
        <textarea
          id="code"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          rows={14}
          required
        />

        <button type="submit" disabled={loading || code.trim().length === 0}>
          {loading ? "Analyzing..." : "Analyze"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="results">
          <h2>Bottlenecks</h2>
          <ul>
            {result.bottlenecks.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>

          <h2>Recommendations</h2>
          <ul>
            {result.recommendations.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
