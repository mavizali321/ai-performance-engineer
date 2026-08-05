export interface AnalysisRequest {
  code?: string;
  url?: string;
  language: string;
  goal?: string;
}

export interface AnalysisResult {
  id: string;
  bottlenecks: string[];
  recommendations: string[];
  report_path: string;
}

export class AnalysisApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "AnalysisApiError";
    this.status = status;
  }
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export async function analyzeCode(request: AnalysisRequest): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE_URL}/api/v1/analysis`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new AnalysisApiError(response.status, await extractErrorDetail(response));
  }

  return response.json() as Promise<AnalysisResult>;
}

/**
 * FastAPI returns `{"detail": "..."}` for our own HTTPExceptions but
 * `{"detail": [{"msg": "...", ...}, ...]}` for pydantic validation errors —
 * normalize both into a single readable string for the UI.
 */
async function extractErrorDetail(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    const detail = (body as { detail?: unknown })?.detail;
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail
        .map((issue) => (issue as { msg?: string })?.msg)
        .filter((msg): msg is string => Boolean(msg))
        .join("; ");
    }
  } catch {
    // Response body wasn't JSON — fall through to the generic message below.
  }
  return `Request failed with status ${response.status}`;
}
