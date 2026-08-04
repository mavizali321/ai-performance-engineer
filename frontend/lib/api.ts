export interface AnalysisRequest {
  code: string;
  language: string;
  goal?: string;
}

export interface AnalysisResult {
  id: string;
  bottlenecks: string[];
  recommendations: string[];
  report_path: string;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function analyzeCode(request: AnalysisRequest): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE_URL}/api/v1/analysis`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Analysis request failed (${response.status}): ${detail}`);
  }

  return response.json() as Promise<AnalysisResult>;
}
