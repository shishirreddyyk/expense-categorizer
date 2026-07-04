import { useState } from "react";
import { createTransaction } from "../api";

interface Props {
  onAdded: () => void;
}

export function TransactionForm({ onAdded }: Props) {
  const [description, setDescription] = useState("");
  const [amount, setAmount] = useState("");
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    if (!description || !amount) return;
    setBusy(true);
    try {
      await createTransaction({ description, amount, date });
      setDescription("");
      setAmount("");
      onAdded();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="card form">
      <input
        placeholder="Description (e.g. AWS monthly bill)"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <input
        placeholder="Amount"
        type="number"
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
      />
      <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      <button onClick={submit} disabled={busy}>
        {busy ? "Adding..." : "Add & categorize"}
      </button>
    </div>
  );
}
