export type CategorySource = "llm" | "rule" | "manual";

export interface Transaction {
  id: number;
  description: string;
  merchant: string;
  amount: string;
  date: string;
  category: string;
  categorized_by: CategorySource;
  created_at: string;
}

export interface SummaryRow {
  category: string;
  count: number;
  total: string;
}

export interface SummaryResponse {
  categories: string[];
  summary: SummaryRow[];
}

export interface NewTransaction {
  description: string;
  merchant?: string;
  amount: string;
  date: string;
}
