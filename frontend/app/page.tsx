"use client";

import { useState } from "react";
import AnalysisForm from "../components/AnalysisForm";
import ErrorBanner from "../components/ErrorBanner";
import ResultsPanel from "../components/ResultsPanel";
import { analyzeCode, type AnalysisRequest, type AnalysisResult } from "../lib/api";

export default function HomePage() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleAnalyze(request: AnalysisRequest) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await analyzeCode(request));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <header>
        <h1>AI Performance Engineer</h1>
        <p>Submit a URL or paste code to get AI-generated performance bottlenecks and recommendations.</p>
      </header>

      <AnalysisForm onSubmit={handleAnalyze} isSubmitting={loading} />

      {error && <ErrorBanner message={error} />}
      {result && <ResultsPanel result={result} />}
    </main>
  );
}
