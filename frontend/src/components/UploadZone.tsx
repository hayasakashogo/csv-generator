import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, FileText, X } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  label: string;
  file: File | null;
  onFile: (file: File) => void;
  onClear: () => void;
}

export function UploadZone({ label, file, onFile, onClear }: Props) {
  const onDrop = useCallback(
    (accepted: File[]) => {
      if (accepted[0]) onFile(accepted[0]);
    },
    [onFile]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"], "text/plain": [".csv"], "application/vnd.ms-excel": [".csv"] },
    multiple: false,
  });

  return (
    <div className="flex flex-col gap-2">
      <p className="text-sm font-medium text-foreground">{label}</p>
      {file ? (
        <div className="flex items-center justify-between rounded-lg border border-border bg-secondary/50 px-3 py-2">
          <div className="flex items-center gap-2 text-sm text-foreground">
            <FileText size={16} className="text-primary" />
            <span className="truncate max-w-[180px]">{file.name}</span>
          </div>
          <button
            onClick={onClear}
            className="text-muted-foreground hover:text-destructive transition-colors"
          >
            <X size={16} />
          </button>
        </div>
      ) : (
        <div
          {...getRootProps()}
          className={cn(
            "flex flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed px-4 py-6 cursor-pointer transition-colors",
            isDragActive
              ? "border-primary bg-primary/5"
              : "border-border hover:border-primary/50 hover:bg-accent/30"
          )}
        >
          <input {...getInputProps()} />
          <Upload size={20} className="text-muted-foreground" />
          <p className="text-xs text-muted-foreground text-center">
            {isDragActive ? "ドロップしてください" : "CSVをドロップ または クリック"}
          </p>
        </div>
      )}
    </div>
  );
}
