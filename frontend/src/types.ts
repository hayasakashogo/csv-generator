export type Source = "card" | "bank" | "fixed" | "manual";

export interface JournalRow {
  id: string;
  source: Source;
  date: string;
  debit_account: string;
  debit_tax: string;
  amount: number;
  credit_account: string;
  credit_tax: string;
  memo: string;
  needs_review: boolean;
}

export interface ProcessResponse {
  card: JournalRow[];
  bank: JournalRow[];
  fixed: JournalRow[];
}
