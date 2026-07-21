import { cn } from "@/lib/utils";

interface Props {
  year: number;
  month: number;
  onChange: (year: number, month: number) => void;
  className?: string;
}

const YEARS = Array.from({ length: 5 }, (_, i) => 2024 + i);
const MONTHS = Array.from({ length: 12 }, (_, i) => i + 1);

export function MonthSelector({ year, month, onChange, className }: Props) {
  return (
    <div className={cn("flex items-center gap-2", className)}>
      <select
        value={year}
        onChange={(e) => onChange(Number(e.target.value), month)}
        className="h-9 rounded-md border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
      >
        {YEARS.map((y) => (
          <option key={y} value={y}>
            {y}年
          </option>
        ))}
      </select>
      <select
        value={month}
        onChange={(e) => onChange(year, Number(e.target.value))}
        className="h-9 rounded-md border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
      >
        {MONTHS.map((m) => (
          <option key={m} value={m}>
            {m}月
          </option>
        ))}
      </select>
    </div>
  );
}
