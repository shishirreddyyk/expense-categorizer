import type { Transaction } from "../types";
import { overrideCategory } from "../api";

interface Props {
  transactions: Transaction[];
  categories: string[];
  onChanged: () => void;
}

export function TransactionTable({ transactions, categories, onChanged }: Props) {
  const change = async (id: number, category: string) => {
    await overrideCategory(id, category);
    onChanged();
  };

  if (transactions.length === 0) {
    return <p className="empty">No transactions yet. Add one above.</p>;
  }

  return (
    <table className="card">
      <thead>
        <tr>
          <th>Date</th>
          <th>Description</th>
          <th>Amount</th>
          <th>Category</th>
          <th>By</th>
        </tr>
      </thead>
      <tbody>
        {transactions.map((tx) => (
          <tr key={tx.id}>
            <td>{tx.date}</td>
            <td>{tx.description}</td>
            <td>${tx.amount}</td>
            <td>
              <select value={tx.category} onChange={(e) => change(tx.id, e.target.value)}>
                {categories.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </td>
            <td>
              <span className={`badge badge-${tx.categorized_by}`}>{tx.categorized_by}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
