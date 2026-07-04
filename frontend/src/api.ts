import type { Transaction, SummaryResponse, NewTransaction } from "./types";

const BASE = "/api";

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

export function listTransactions(): Promise<Transaction[]> {
  return fetch(`${BASE}/transactions/`).then((r) => json<Transaction[]>(r));
}

export function createTransaction(tx: NewTransaction): Promise<Transaction> {
  return fetch(`${BASE}/transactions/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(tx),
  }).then((r) => json<Transaction>(r));
}

export function overrideCategory(id: number, category: string): Promise<Transaction> {
  return fetch(`${BASE}/transactions/${id}/`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ category }),
  }).then((r) => json<Transaction>(r));
}

export function getSummary(): Promise<SummaryResponse> {
  return fetch(`${BASE}/summary/`).then((r) => json<SummaryResponse>(r));
}
