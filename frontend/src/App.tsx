import { useState, useCallback } from "react";
import { Download, Play, BookOpen } from "lucide-react";
import { UploadZone } from "@/components/UploadZone";
import { MonthSelector } from "@/components/MonthSelector";
import { JournalTable } from "@/components/JournalTable";
import { ReviewBanner } from "@/components/ReviewBanner";
import type { JournalRow } from "@/types";

function detectMonthFromFilename(name: string): { year: number; month: number } | null {
  const m = name.match(/(\d{4})(\d{2})/);
  if (!m) return null;
  const year = Number(m[1]);
  const month = Number(m[2]);
  if (year < 2020 || year > 2035 || month < 1 || month > 12) return null;
  return { year, month };
}

const today = new Date();

export default function App() {
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [cardFile, setCardFile] = useState<File | null>(null);
  const [bankFile, setBankFile] = useState<File | null>(null);
  const [rows, setRows] = useState<JournalRow[]>([]);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [processed, setProcessed] = useState(false);

  const handleCardFile = useCallback((file: File) => {
    setCardFile(file);
    const detected = detectMonthFromFilename(file.name);
    if (detected) {
      setYear(detected.year);
      setMonth(detected.month);
    }
  }, []);

  const handleBankFile = useCallback((file: File) => {
    setBankFile(file);
    const detected = detectMonthFromFilename(file.name);
    if (detected) {
      setYear(detected.year);
      setMonth(detected.month);
    }
  }, []);

  const handleProcess = useCallback(async () => {
    if (!cardFile && !bankFile) {
      setError("カードまたは銀行のCSVをアップロードしてください");
      return;
    }
    setLoading(true);
    setError(null);

    const form = new FormData();
    form.append("year", String(year));
    form.append("month", String(month));
    if (cardFile) form.append("card_file", cardFile);
    if (bankFile) form.append("bank_file", bankFile);

    try {
      const res = await fetch("/api/process", { method: "POST", body: form });
      if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `HTTP ${res.status}`);
      }
      const data = await res.json();
      const all: JournalRow[] = [...data.card, ...data.bank, ...data.fixed];
      setRows(all);
      setProcessed(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "処理に失敗しました");
    } finally {
      setLoading(false);
    }
  }, [cardFile, bankFile, year, month]);

  const handleExport = useCallback(async (source: "card" | "bank") => {
    const filtered = rows.filter((r) => r.source === source);
    if (filtered.length === 0) return;
    setExporting(true);
    setError(null);

    try {
      const res = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rows: filtered, year, month }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const ym = `${year}${String(month).padStart(2, "0")}`;
      a.download = `smart_${source}_${ym}.csv`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "エクスポートに失敗しました");
    } finally {
      setExporting(false);
    }
  }, [rows, year, month]);

  const reviewCount = rows.filter((r) => r.needs_review).length;

  return (
    <div className="flex min-h-screen bg-background">
      {/* サイドバー */}
      <aside className="w-64 shrink-0 border-r border-border bg-card flex flex-col sticky top-0 h-screen overflow-y-auto">
        {/* ロゴ */}
        <div className="flex items-center gap-2.5 px-5 py-5 border-b border-border">
          <BookOpen size={20} className="text-primary shrink-0" />
          <span className="text-sm font-semibold text-foreground leading-tight">
            やよい仕訳<br />ジェネレーター
          </span>
        </div>

        <div className="flex flex-col gap-5 px-4 py-5 flex-1">
          {/* 対象月 */}
          <div className="flex flex-col gap-1.5">
            <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide">対象月</p>
            <MonthSelector
              year={year}
              month={month}
              onChange={(y, m) => { setYear(y); setMonth(m); }}
            />
          </div>

          {/* アップロード */}
          <div className="flex flex-col gap-4">
            <UploadZone
              label="カード明細"
              file={cardFile}
              onFile={handleCardFile}
              onClear={() => setCardFile(null)}
            />
            <UploadZone
              label="銀行明細"
              file={bankFile}
              onFile={handleBankFile}
              onClear={() => setBankFile(null)}
            />
          </div>

          {/* アクション */}
          <div className="flex flex-col gap-2 mt-auto">
            <button
              onClick={handleProcess}
              disabled={loading || (!cardFile && !bankFile)}
              className="flex items-center justify-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-medium text-primary-foreground hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <Play size={14} />
              {loading ? "処理中..." : "処理実行"}
            </button>
            {processed && rows.some((r) => r.source === "card") && (
              <button
                onClick={() => handleExport("card")}
                disabled={exporting}
                className="flex items-center justify-center gap-2 rounded-lg border border-border bg-background px-4 py-2.5 text-sm font-medium hover:bg-accent transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Download size={14} />
                {exporting ? "生成中..." : "カード用CSV"}
              </button>
            )}
            {processed && rows.some((r) => r.source === "bank") && (
              <button
                onClick={() => handleExport("bank")}
                disabled={exporting}
                className="flex items-center justify-center gap-2 rounded-lg border border-border bg-background px-4 py-2.5 text-sm font-medium hover:bg-accent transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Download size={14} />
                {exporting ? "生成中..." : "銀行用CSV"}
              </button>
            )}
          </div>
        </div>
      </aside>

      {/* メインコンテンツ */}
      <div className="flex-1 flex flex-col min-w-0">
        <main className="flex-1 px-6 py-6 flex flex-col gap-4">
          {error && (
            <div className="rounded-lg border border-destructive/50 bg-destructive/10 px-4 py-3 text-sm text-destructive">
              {error}
            </div>
          )}

          {processed && <ReviewBanner count={reviewCount} />}

          {processed ? (
            <div className="rounded-xl border border-border bg-card p-5 flex-1">
              <JournalTable rows={rows} onChange={setRows} />
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center flex-1 text-muted-foreground">
              <BookOpen size={40} className="mb-4 opacity-30" />
              <p className="text-sm">
                CSVをアップロードして「処理実行」を押すと仕訳が表示されます
              </p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
