import type { AnalysisResult } from "../lib/api";

interface ResultsPanelProps {
  result: AnalysisResult;
}

export default function ResultsPanel({ result }: ResultsPanelProps) {
  return (
    <section className="results" aria-live="polite">
      <FindingsList
        title="Bottlenecks"
        items={result.bottlenecks}
        emptyText="No bottlenecks reported."
      />
      <FindingsList
        title="Recommendations"
        items={result.recommendations}
        emptyText="No recommendations reported."
      />
      <p className="report-path">Report saved to {result.report_path}</p>
    </section>
  );
}

interface FindingsListProps {
  title: string;
  items: string[];
  emptyText: string;
}

function FindingsList({ title, items, emptyText }: FindingsListProps) {
  return (
    <div className="findings">
      <h2>{title}</h2>
      {items.length > 0 ? (
        <ul>
          {items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="empty">{emptyText}</p>
      )}
    </div>
  );
}
