import { useCallback, useEffect, useState } from "react";
import type { Transaction, SummaryResponse } from "./types";
import { listTransactions, getSummary } from "./api";
import { TransactionForm } from "./components/TransactionForm";
import { TransactionTable } from "./components/TransactionTable";
import { SummaryPanel } from "./components/SummaryPanel";

export default function App() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [txs, sum] = await Promise.all([listTransactions(), getSummary()]);
      setTransactions(txs);
      setSummary(sum);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load data");
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return (
    <div className="app">
      <header>
        <h1>Expense Categorizer</h1>
        <p>Add an expense and it gets auto-categorized. Override any row by hand.</p>
      </header>

      {error && <div className="error">Backend unreachable: {error}</div>}

      <div className="grid">
        <section>
          <TransactionForm onAdded={refresh} />
          <TransactionTable
            transactions={transactions}
            categories={summary?.categories ?? []}
            onChanged={refresh}
          />
        </section>
        <aside>
          <SummaryPanel summary={summary} />
        </aside>
      </div>
    </div>
  );
}
