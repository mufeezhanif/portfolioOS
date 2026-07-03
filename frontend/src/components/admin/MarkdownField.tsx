import MDEditor from "@uiw/react-md-editor";
import { useEffect } from "react";

interface MarkdownFieldProps {
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
}

export function MarkdownField({ value, onChange, disabled }: MarkdownFieldProps) {
  useEffect(() => {
    document.documentElement.setAttribute("data-color-mode", "light");
  }, []);

  return (
    <div data-color-mode="light" className="rounded-md border">
      <MDEditor
        value={value}
        onChange={(v) => onChange(v ?? "")}
        preview="live"
        height={280}
        visibleDragbar={false}
        textareaProps={{ disabled }}
      />
    </div>
  );
}
