import { useState, useRef, useCallback, useMemo, useEffect } from "react";
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
  createColumnHelper,
  type SortingState,
} from "@tanstack/react-table";
import { ArrowUpDown, ArrowUp, ArrowDown, Plus, Trash2, Eye, EyeOff } from "lucide-react";
import { cn } from "@/lib/utils";
import type { JournalRow, Source } from "@/types";

interface Props {
  rows: JournalRow[];
  onChange: React.Dispatch<React.SetStateAction<JournalRow[]>>;
}

const TABS: { key: Source | "all"; label: string }[] = [
  { key: "all", label: "全件" },
  { key: "card", label: "カード" },
  { key: "manual", label: "手動" },
];

const ACCOUNT_OPTIONS = [
  "水道光熱費", "通信費", "消耗品費", "支払手数料", "旅費交通費", "地代家賃",
  "普通預金", "前払金", "売掛金", "受取報酬の源泉徴収税",
  "事業主貸", "事業主借",
  "売上高", "受取利息",
];

const TAX_OPTIONS = [
  "課対仕入10%",
  "課対仕入8%",
  "課対売上10%",
  "課対売上8%",
  "対象外",
  "不課税",
];

function EditableCell({
  value,
  onSave,
  className,
}: {
  value: string;
  onSave: (v: string) => void;
  className?: string;
}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(value);
  const inputRef = useRef<HTMLInputElement>(null);

  const commit = useCallback(() => {
    setEditing(false);
    if (draft !== value) onSave(draft);
  }, [draft, value, onSave]);

  if (editing) {
    return (
      <input
        ref={inputRef}
        value={draft}
        autoFocus
        onChange={(e) => setDraft(e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => {
          if (e.key === "Enter") commit();
          if (e.key === "Escape") {
            setDraft(value);
            setEditing(false);
          }
        }}
        className="w-full bg-background border border-ring rounded px-1 py-0.5 text-sm focus:outline-none"
      />
    );
  }

  return (
    <span
      onDoubleClick={() => {
        setDraft(value);
        setEditing(true);
      }}
      title="ダブルクリックで編集"
      className={cn("cursor-pointer select-none block truncate", className)}
    >
      {value || <span className="text-muted-foreground italic">—</span>}
    </span>
  );
}

function DateCell({ value, onSave }: { value: string; onSave: (v: string) => void }) {
  // データは YYYY/MM/DD、input[type=date] は YYYY-MM-DD
  const toInput = (v: string) => v.replace(/\//g, "-");
  const toData  = (v: string) => v.replace(/-/g, "/");

  return (
    <input
      type="date"
      value={toInput(value)}
      onChange={(e) => { if (e.target.value) onSave(toData(e.target.value)); }}
      className="w-full bg-transparent text-sm focus:outline-none cursor-pointer"
    />
  );
}

function AccountCell({
  value,
  onSave,
  className,
}: {
  value: string;
  onSave: (v: string) => void;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState(value);
  const [dropPos, setDropPos] = useState({ top: 0, left: 0, width: 0 });
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const commit = useCallback(() => {
    setOpen(false);
    if (draft !== value) onSave(draft);
  }, [draft, value, onSave]);

  useEffect(() => {
    if (!open) return;
    const handler = (e: MouseEvent) => {
      if (!containerRef.current?.contains(e.target as Node)) commit();
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [open, commit]);

  // position: fixed で計算（テーブルのoverflow clippingを回避）
  useEffect(() => {
    if (open && inputRef.current) {
      const r = inputRef.current.getBoundingClientRect();
      setDropPos({ top: r.bottom + 2, left: r.left, width: r.width });
    }
  }, [open]);

  const filtered = ACCOUNT_OPTIONS.filter((a) => draft === "" || a.includes(draft));

  if (!open) {
    return (
      <span
        onClick={() => { setDraft(value); setOpen(true); }}
        className={cn("cursor-pointer select-none block truncate", className)}
      >
        {value || <span className="text-muted-foreground italic">—</span>}
      </span>
    );
  }

  return (
    <div ref={containerRef}>
      <input
        ref={inputRef}
        autoFocus
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter") commit();
          if (e.key === "Escape") { setDraft(value); setOpen(false); }
        }}
        className="w-full bg-background border border-ring rounded px-1 py-0.5 text-sm focus:outline-none"
      />
      {filtered.length > 0 && (
        <ul
          style={{ position: "fixed", top: dropPos.top, left: dropPos.left, minWidth: dropPos.width }}
          className="z-[9999] max-h-52 w-44 overflow-y-auto rounded border border-border bg-white shadow-lg text-sm text-black"
        >
          {filtered.map((a) => (
            <li
              key={a}
              onMouseDown={(e) => { e.preventDefault(); onSave(a); setOpen(false); }}
              className="px-2 py-1.5 cursor-pointer hover:bg-accent"
            >
              {a}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function SelectCell({
  value,
  options,
  onSave,
}: {
  value: string;
  options: string[];
  onSave: (v: string) => void;
}) {
  const [editing, setEditing] = useState(false);

  if (editing) {
    return (
      <select
        autoFocus
        value={value}
        onChange={(e) => {
          onSave(e.target.value);
          setEditing(false);
        }}
        onBlur={() => setEditing(false)}
        className="w-full bg-background border border-ring rounded px-1 py-0.5 text-xs focus:outline-none"
      >
        {options.map((o) => (
          <option key={o} value={o}>
            {o}
          </option>
        ))}
      </select>
    );
  }

  return (
    <span
      onDoubleClick={() => setEditing(true)}
      title="ダブルクリックで編集"
      className="cursor-pointer select-none text-xs text-muted-foreground"
    >
      {value}
    </span>
  );
}

const col = createColumnHelper<JournalRow>();

export function JournalTable({ rows, onChange }: Props) {
  const [activeTab, setActiveTab] = useState<Source | "all">("all");
  const [sorting, setSorting] = useState<SortingState>([]);
  const [showTax, setShowTax] = useState(false);

  const update = useCallback(
    (id: string, key: keyof JournalRow, value: string | number | boolean) => {
      onChange((prev) =>
        prev.map((r) => {
          if (r.id !== id) return r;
          const updated = { ...r, [key]: value };
          updated.needs_review =
            String(updated.debit_account).startsWith("!") ||
            String(updated.credit_account).startsWith("!");
          return updated;
        })
      );
    },
    [onChange]
  );

  const deleteRow = useCallback(
    (id: string) => onChange((prev) => prev.filter((r) => r.id !== id)),
    [onChange]
  );

  const addRow = useCallback(() => {
    const today = new Date();
    const pad = (n: number) => String(n).padStart(2, "0");
    const dateStr = `${today.getFullYear()}${pad(today.getMonth() + 1)}${pad(today.getDate())}`;
    const newRow: JournalRow = {
      id: `manual-${Date.now()}`,
      source: "manual",
      date: dateStr,
      debit_account: "",
      debit_tax: "課対仕入10%",
      amount: 0,
      credit_account: "事業主貸",
      credit_tax: "対象外",
      memo: "",
      needs_review: false,
    };
    onChange((prev) => [...prev, newRow]);
  }, [onChange]);

  const filtered = useMemo(
    () => (activeTab === "all" ? rows : rows.filter((r) => r.source === activeTab)),
    [rows, activeTab]
  );

  const tabCounts = useMemo<Record<string, number>>(
    () => ({
      all: rows.length,
      card: rows.filter((r) => r.source === "card").length,
      manual: rows.filter((r) => r.source === "manual").length,
    }),
    [rows]
  );

  const totalAmount = useMemo(
    () => filtered.reduce((sum, r) => sum + (Number(r.amount) || 0), 0),
    [filtered]
  );

  const columns = useMemo(() => [
    col.accessor("date", {
      header: "日付",
      cell: (info) => (
        <DateCell
          value={info.getValue()}
          onSave={(v) => update(info.row.original.id, "date", v)}
        />
      ),
      size: 130,
    }),
    col.accessor("debit_account", {
      header: "借方科目",
      cell: (info) => (
        <AccountCell
          value={info.getValue()}
          onSave={(v) => update(info.row.original.id, "debit_account", v)}
          className={info.getValue().startsWith("!") ? "text-destructive font-medium" : ""}
        />
      ),
      size: 140,
    }),
    col.accessor("debit_tax", {
      header: "借方税区分",
      cell: (info) => (
        <SelectCell
          value={info.getValue()}
          options={TAX_OPTIONS}
          onSave={(v) => update(info.row.original.id, "debit_tax", v)}
        />
      ),
      size: 120,
    }),
    col.accessor("amount", {
      header: "金額",
      cell: (info) => (
        <EditableCell
          value={info.getValue().toLocaleString("ja-JP")}
          onSave={(v) => update(info.row.original.id, "amount", Number(v.replace(/,/g, "")) || 0)}
          className="text-right tabular-nums"
        />
      ),
      size: 100,
    }),
    col.accessor("credit_account", {
      header: "貸方科目",
      cell: (info) => (
        <AccountCell
          value={info.getValue()}
          onSave={(v) => update(info.row.original.id, "credit_account", v)}
          className={info.getValue().startsWith("!") ? "text-destructive font-medium" : ""}
        />
      ),
      size: 140,
    }),
    col.accessor("credit_tax", {
      header: "貸方税区分",
      cell: (info) => (
        <SelectCell
          value={info.getValue()}
          options={TAX_OPTIONS}
          onSave={(v) => update(info.row.original.id, "credit_tax", v)}
        />
      ),
      size: 120,
    }),
    col.accessor("memo", {
      header: "摘要",
      cell: (info) => (
        <EditableCell
          value={info.getValue()}
          onSave={(v) => update(info.row.original.id, "memo", v)}
        />
      ),
    }),
    col.display({
      id: "actions",
      header: "",
      cell: (info) => (
        <button
          onClick={() => deleteRow(info.row.original.id)}
          className="text-muted-foreground hover:text-destructive transition-colors"
        >
          <Trash2 size={14} />
        </button>
      ),
      size: 36,
    }),
  ], [update, deleteRow]);

  const columnVisibility = useMemo(
    () => ({ debit_tax: showTax, credit_tax: showTax }),
    [showTax]
  );

  const table = useReactTable({
    data: filtered,
    columns,
    state: { sorting, columnVisibility },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  return (
    <div className="flex flex-col gap-3">
      {/* タブ */}
      <div className="flex items-end gap-1 border-b border-border">
        {TABS.filter((t) => tabCounts[t.key] > 0 || t.key === "all").map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={cn(
              "px-4 py-2 text-sm font-medium border-b-2 transition-colors -mb-px",
              activeTab === tab.key
                ? "border-primary text-primary"
                : "border-transparent text-muted-foreground hover:text-foreground"
            )}
          >
            {tab.label}
            <span className="ml-1.5 text-xs rounded-full bg-muted px-1.5 py-0.5">
              {tabCounts[tab.key]}
            </span>
          </button>
        ))}
        <div className="ml-auto mb-1">
          <button
            onClick={() => setShowTax((v) => !v)}
            className={cn(
              "flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-medium transition-colors border",
              showTax
                ? "border-primary text-primary bg-primary/5"
                : "border-border text-muted-foreground hover:text-foreground"
            )}
          >
            {showTax ? <Eye size={13} /> : <EyeOff size={13} />}
            税区分
          </button>
        </div>
      </div>

      {/* テーブル */}
      <div className="overflow-x-auto rounded-lg border border-border">
        <table className="w-full text-sm">
          <thead>
            {table.getHeaderGroups().map((hg) => (
              <tr key={hg.id} className="border-b border-border bg-muted/50">
                {hg.headers.map((header) => (
                  <th
                    key={header.id}
                    style={{ width: header.getSize() }}
                    className="px-3 py-2 text-left text-xs font-medium text-muted-foreground"
                  >
                    {header.column.getCanSort() ? (
                      <button
                        onClick={header.column.getToggleSortingHandler()}
                        className="flex items-center gap-1 hover:text-foreground transition-colors"
                      >
                        {flexRender(header.column.columnDef.header, header.getContext())}
                        {header.column.getIsSorted() === "asc" ? (
                          <ArrowUp size={12} />
                        ) : header.column.getIsSorted() === "desc" ? (
                          <ArrowDown size={12} />
                        ) : (
                          <ArrowUpDown size={12} className="opacity-40" />
                        )}
                      </button>
                    ) : (
                      flexRender(header.column.columnDef.header, header.getContext())
                    )}
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody>
            {table.getRowModel().rows.length === 0 ? (
              <tr>
                <td
                  colSpan={columns.length}
                  className="px-3 py-8 text-center text-sm text-muted-foreground"
                >
                  データがありません
                </td>
              </tr>
            ) : (
              table.getRowModel().rows.map((row) => (
                <tr
                  key={row.id}
                  className={cn(
                    "border-b border-border last:border-0 transition-colors",
                    row.original.needs_review
                      ? "bg-red-50 dark:bg-red-950/40 hover:bg-red-100 dark:hover:bg-red-950/60"
                      : "hover:bg-muted/30"
                  )}
                >
                  {row.getVisibleCells().map((cell) => (
                    <td key={cell.id} className="px-3 py-2 max-w-[200px]">
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
          {filtered.length > 0 && (
            <tfoot>
              <tr className="border-t-2 border-border bg-muted/50 font-semibold">
                {table.getVisibleLeafColumns().map((column) => (
                  <td key={column.id} className="px-3 py-2">
                    {column.id === "date" ? (
                      <span className="text-sm">合計（{filtered.length}件）</span>
                    ) : column.id === "amount" ? (
                      <span className="block text-right tabular-nums">
                        {totalAmount.toLocaleString("ja-JP")}
                      </span>
                    ) : null}
                  </td>
                ))}
              </tr>
            </tfoot>
          )}
        </table>
      </div>

      {/* 行追加 */}
      <button
        onClick={addRow}
        className="flex items-center gap-2 self-start text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        <Plus size={15} />
        行を追加
      </button>
    </div>
  );
}
