import { AlertTriangle } from "lucide-react";

interface Props {
  count: number;
}

export function ReviewBanner({ count }: Props) {
  if (count === 0) return null;

  return (
    <div className="flex items-center gap-3 rounded-lg border border-yellow-300 bg-yellow-50 dark:border-yellow-700 dark:bg-yellow-950/40 px-4 py-3">
      <AlertTriangle size={16} className="text-yellow-600 dark:text-yellow-400 shrink-0" />
      <p className="text-sm text-yellow-800 dark:text-yellow-300">
        <span className="font-semibold">{count}件</span> の要確認行があります。勘定科目を確認・修正してからダウンロードしてください。
      </p>
    </div>
  );
}
