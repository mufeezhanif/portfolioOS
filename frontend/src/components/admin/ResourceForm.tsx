import { useForm } from "react-hook-form";

import type { FieldConfig } from "@/admin/resources";
import { MarkdownField } from "@/components/admin/MarkdownField";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";

function normalizeValue(field: FieldConfig, value: unknown): unknown {
  if (field.type === "string-list") {
    if (Array.isArray(value)) return value.join("\n");
    return "";
  }
  if (field.type === "json") {
    if (typeof value === "object" && value !== null) return JSON.stringify(value, null, 2);
    return typeof value === "string" ? value : "{}";
  }
  if (field.type === "checkbox") return Boolean(value);
  if (value === null || value === undefined) return "";
  return value;
}

function serializeValue(field: FieldConfig, value: unknown): unknown {
  if (field.type === "string-list") {
    const text = String(value ?? "");
    return text
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);
  }
  if (field.type === "json") {
    const text = String(value ?? "{}").trim();
    if (!text) return {};
    return JSON.parse(text) as Record<string, unknown>;
  }
  if (field.type === "number") {
    if (value === "" || value === null || value === undefined) return null;
    return Number(value);
  }
  if (field.type === "checkbox") return Boolean(value);
  if (field.type === "date") {
    const text = String(value ?? "").trim();
    return text || null;
  }
  const text = String(value ?? "").trim();
  return text || null;
}

interface ResourceFormProps {
  fields: FieldConfig[];
  initialValues?: Record<string, unknown>;
  defaults?: Record<string, unknown>;
  isEdit?: boolean;
  submitting?: boolean;
  onSubmit: (values: Record<string, unknown>) => Promise<void>;
  onCancel: () => void;
}

export function ResourceForm({
  fields,
  initialValues,
  defaults = {},
  isEdit = false,
  submitting = false,
  onSubmit,
  onCancel,
}: ResourceFormProps) {
  const visibleFields = fields.filter((f) => !(f.createOnly && isEdit));

  const { register, handleSubmit, setValue, watch } = useForm({
    defaultValues: Object.fromEntries(
      visibleFields.map((field) => [
        field.name,
        normalizeValue(field, initialValues?.[field.name] ?? defaults[field.name]),
      ]),
    ),
  });

  const submit = handleSubmit(async (values) => {
    const payload: Record<string, unknown> = {};
    for (const field of visibleFields) {
      const serialized = serializeValue(field, values[field.name]);
      if (serialized !== null && serialized !== "") {
        payload[field.name] = serialized;
      } else if (field.type === "checkbox") {
        payload[field.name] = false;
      }
    }
    await onSubmit(payload);
  });

  return (
    <form className="flex flex-col gap-4" onSubmit={(e) => void submit(e)}>
      {visibleFields.map((field) => {
        const id = `field-${field.name}`;

        if (field.type === "markdown") {
          return (
            <div key={field.name} className="flex flex-col gap-2">
              <Label htmlFor={id}>{field.label}</Label>
              <MarkdownField
                value={String(watch(field.name) ?? "")}
                onChange={(v) => setValue(field.name, v)}
                disabled={submitting}
              />
            </div>
          );
        }

        if (field.type === "select" && field.options) {
          return (
            <div key={field.name} className="flex flex-col gap-2">
              <Label htmlFor={id}>{field.label}</Label>
              <Select
                value={String(watch(field.name) ?? "")}
                onValueChange={(v) => setValue(field.name, v)}
                disabled={submitting}
              >
                <SelectTrigger id={id}>
                  <SelectValue placeholder={`Select ${field.label.toLowerCase()}`} />
                </SelectTrigger>
                <SelectContent>
                  {field.options.map((opt) => (
                    <SelectItem key={opt.value} value={opt.value}>
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          );
        }

        if (field.type === "checkbox") {
          return (
            <label key={field.name} className="flex items-center gap-2 text-sm">
              <input type="checkbox" {...register(field.name)} disabled={submitting} />
              {field.label}
            </label>
          );
        }

        if (field.type === "textarea" || field.type === "string-list" || field.type === "json") {
          return (
            <div key={field.name} className="flex flex-col gap-2">
              <Label htmlFor={id}>{field.label}</Label>
              <Textarea
                id={id}
                rows={field.type === "json" ? 8 : field.type === "string-list" ? 4 : 3}
                placeholder={field.placeholder}
                {...register(field.name)}
                disabled={submitting}
              />
            </div>
          );
        }

        return (
          <div key={field.name} className="flex flex-col gap-2">
            <Label htmlFor={id}>{field.label}</Label>
            <Input
              id={id}
              type={field.type === "number" ? "number" : field.type === "date" ? "date" : "text"}
              placeholder={field.placeholder}
              {...register(field.name)}
              disabled={submitting}
            />
          </div>
        );
      })}

      <div className="flex gap-2 pt-2">
        <Button type="submit" disabled={submitting}>
          {submitting ? "Saving…" : isEdit ? "Save changes" : "Create"}
        </Button>
        <Button type="button" variant="outline" onClick={onCancel} disabled={submitting}>
          Cancel
        </Button>
      </div>
    </form>
  );
}
