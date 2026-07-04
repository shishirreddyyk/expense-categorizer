import type { SummaryResponse } from "../types";

interface Props {
  summary: SummaryResponse | null;
}

export function SummaryPanel({ summary }: Props) {
  if (!summary || summary.summary.length === 0) {
    return (
      <div className="card">
        <h2>By category</h2>
        <p className="empty">No spend yet.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h2>By category</h2>
      <ul className="summary">
        {summary.summary.map((row) => (
          <li key={row.category}>
            <span>{row.category}</span>
            <span className="total">${row.total} <small>({row.count})</small></span>
          </li>
        ))}
      </ul>
    </div>
  );
}
