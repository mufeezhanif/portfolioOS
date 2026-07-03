export type FieldType =
  | "text"
  | "textarea"
  | "markdown"
  | "number"
  | "checkbox"
  | "select"
  | "json"
  | "date"
  | "string-list";

export interface FieldOption {
  value: string;
  label: string;
}

export interface FieldConfig {
  name: string;
  label: string;
  type: FieldType;
  options?: FieldOption[];
  required?: boolean;
  createOnly?: boolean;
  placeholder?: string;
}

export interface ColumnConfig {
  key: string;
  label: string;
  sortable?: boolean;
  render?: (value: unknown, row: Record<string, unknown>) => string;
}

export interface ResourceConfig {
  slug: string;
  label: string;
  apiPath: string;
  columns: ColumnConfig[];
  fields: FieldConfig[];
  createDefaults: Record<string, unknown>;
}

const contentStatusOptions = [
  { value: "draft", label: "Draft" },
  { value: "review", label: "Review" },
  { value: "published", label: "Published" },
];

const projectStatusOptions = [
  { value: "active", label: "Active" },
  { value: "maintained", label: "Maintained" },
  { value: "archived", label: "Archived" },
];

const skillCategoryOptions = [
  { value: "backend", label: "Backend" },
  { value: "frontend", label: "Frontend" },
  { value: "data", label: "Data" },
  { value: "ml", label: "ML" },
  { value: "devops", label: "DevOps" },
  { value: "other", label: "Other" },
];

const evidenceTypeOptions = [
  { value: "project", label: "Project" },
  { value: "commit", label: "Commit" },
  { value: "blog", label: "Blog" },
];

const experienceKindOptions = [
  { value: "professional", label: "Professional" },
  { value: "leadership", label: "Leadership" },
];

const achievementKindOptions = [
  { value: "hackathon", label: "Hackathon" },
  { value: "award", label: "Award" },
  { value: "cert", label: "Certification" },
];

export const adminResources: ResourceConfig[] = [
  {
    slug: "projects",
    label: "Projects",
    apiPath: "/api/admin/projects",
    columns: [
      { key: "name", label: "Name", sortable: true },
      { key: "slug", label: "Slug", sortable: true },
      { key: "status", label: "Status", sortable: true },
      {
        key: "is_featured",
        label: "Featured",
        render: (v) => (v ? "Yes" : "No"),
      },
    ],
    fields: [
      { name: "name", label: "Name", type: "text", required: true },
      { name: "slug", label: "Slug", type: "text", required: true },
      { name: "github_url", label: "GitHub URL", type: "text" },
      { name: "summary", label: "Summary", type: "textarea" },
      { name: "description_md", label: "Description", type: "markdown" },
      { name: "stack", label: "Stack (comma-separated)", type: "string-list" },
      { name: "status", label: "Status", type: "select", options: projectStatusOptions },
      { name: "stars", label: "Stars", type: "number" },
      { name: "forks", label: "Forks", type: "number" },
      { name: "demo_url", label: "Demo URL", type: "text" },
      { name: "demo_healthy", label: "Demo healthy", type: "checkbox" },
      { name: "is_featured", label: "Featured", type: "checkbox" },
      { name: "sort_order", label: "Sort order", type: "number" },
    ],
    createDefaults: {
      status: "active",
      stack: [],
      stars: 0,
      forks: 0,
      sort_order: 0,
      demo_healthy: true,
    },
  },
  {
    slug: "case-studies",
    label: "Case Studies",
    apiPath: "/api/admin/case-studies",
    columns: [
      { key: "project_id", label: "Project ID" },
      { key: "status", label: "Status", sortable: true },
      { key: "version", label: "Version", sortable: true },
    ],
    fields: [
      { name: "project_id", label: "Project ID", type: "text", required: true },
      { name: "markdown", label: "Markdown", type: "markdown" },
      { name: "structured_json", label: "Structured JSON", type: "json" },
      { name: "status", label: "Status", type: "select", options: contentStatusOptions },
      { name: "version", label: "Version", type: "number" },
    ],
    createDefaults: { status: "draft", version: 1, structured_json: {} },
  },
  {
    slug: "blog-posts",
    label: "Blog Posts",
    apiPath: "/api/admin/blog-posts",
    columns: [
      { key: "title", label: "Title", sortable: true },
      { key: "slug", label: "Slug", sortable: true },
      { key: "status", label: "Status", sortable: true },
    ],
    fields: [
      { name: "title", label: "Title", type: "text", required: true },
      { name: "slug", label: "Slug", type: "text", required: true },
      { name: "case_study_id", label: "Case Study ID", type: "text" },
      { name: "excerpt", label: "Excerpt", type: "textarea" },
      { name: "markdown", label: "Markdown", type: "markdown" },
      { name: "status", label: "Status", type: "select", options: contentStatusOptions },
      { name: "reading_minutes", label: "Reading minutes", type: "number" },
    ],
    createDefaults: { status: "draft" },
  },
  {
    slug: "skills",
    label: "Skills",
    apiPath: "/api/admin/skills",
    columns: [
      { key: "name", label: "Name", sortable: true },
      { key: "category", label: "Category", sortable: true },
      {
        key: "is_public",
        label: "Public",
        render: (v) => (v ? "Yes" : "No"),
      },
    ],
    fields: [
      { name: "name", label: "Name", type: "text", required: true },
      {
        name: "category",
        label: "Category",
        type: "select",
        options: skillCategoryOptions,
        required: true,
      },
      { name: "is_public", label: "Public", type: "checkbox" },
      { name: "sort_order", label: "Sort order", type: "number" },
    ],
    createDefaults: { is_public: true, sort_order: 0, category: "backend" },
  },
  {
    slug: "skill-evidence",
    label: "Skill Evidence",
    apiPath: "/api/admin/skill-evidence",
    columns: [
      { key: "skill_id", label: "Skill ID" },
      { key: "evidence_type", label: "Type" },
      { key: "ref_label", label: "Label" },
    ],
    fields: [
      { name: "skill_id", label: "Skill ID", type: "text", required: true },
      {
        name: "evidence_type",
        label: "Type",
        type: "select",
        options: evidenceTypeOptions,
        required: true,
      },
      { name: "ref_url", label: "Reference URL", type: "text" },
      { name: "ref_label", label: "Reference label", type: "text" },
      { name: "project_id", label: "Project ID", type: "text" },
    ],
    createDefaults: { evidence_type: "project" },
  },
  {
    slug: "experiences",
    label: "Experience",
    apiPath: "/api/admin/experiences",
    columns: [
      { key: "role", label: "Role", sortable: true },
      { key: "org", label: "Organization", sortable: true },
      { key: "kind", label: "Kind" },
    ],
    fields: [
      { name: "role", label: "Role", type: "text", required: true },
      { name: "org", label: "Organization", type: "text", required: true },
      { name: "start_date", label: "Start date", type: "date", required: true },
      { name: "end_date", label: "End date", type: "date" },
      { name: "bullets", label: "Bullets (one per line)", type: "string-list" },
      { name: "kind", label: "Kind", type: "select", options: experienceKindOptions },
    ],
    createDefaults: { kind: "professional", bullets: [] },
  },
  {
    slug: "achievements",
    label: "Achievements",
    apiPath: "/api/admin/achievements",
    columns: [
      { key: "title", label: "Title", sortable: true },
      { key: "event", label: "Event" },
      { key: "kind", label: "Kind" },
    ],
    fields: [
      { name: "title", label: "Title", type: "text", required: true },
      { name: "event", label: "Event", type: "text" },
      { name: "date", label: "Date", type: "date" },
      { name: "description", label: "Description", type: "textarea" },
      { name: "link", label: "Link", type: "text" },
      { name: "kind", label: "Kind", type: "select", options: achievementKindOptions },
    ],
    createDefaults: { kind: "hackathon" },
  },
  {
    slug: "faqs",
    label: "FAQ",
    apiPath: "/api/admin/faqs",
    columns: [
      { key: "question", label: "Question", sortable: true },
      { key: "sort_order", label: "Order", sortable: true },
    ],
    fields: [
      { name: "question", label: "Question", type: "text", required: true },
      { name: "answer_md", label: "Answer", type: "markdown", required: true },
      { name: "sort_order", label: "Sort order", type: "number" },
    ],
    createDefaults: { sort_order: 0 },
  },
  {
    slug: "services",
    label: "Services",
    apiPath: "/api/admin/services",
    columns: [
      { key: "title", label: "Title", sortable: true },
      { key: "sort_order", label: "Order", sortable: true },
    ],
    fields: [
      { name: "title", label: "Title", type: "text", required: true },
      { name: "description_md", label: "Description", type: "markdown", required: true },
      { name: "sort_order", label: "Sort order", type: "number" },
    ],
    createDefaults: { sort_order: 0 },
  },
  {
    slug: "prompts",
    label: "Prompts",
    apiPath: "/api/admin/prompts",
    columns: [
      { key: "key", label: "Key", sortable: true },
      { key: "version", label: "Version", sortable: true },
      {
        key: "is_active",
        label: "Active",
        render: (v) => (v ? "Yes" : "No"),
      },
    ],
    fields: [
      { name: "key", label: "Key", type: "text", required: true, createOnly: true },
      { name: "version", label: "Version", type: "number", createOnly: true },
      { name: "content", label: "Content", type: "markdown", required: true },
      { name: "is_active", label: "Active", type: "checkbox" },
    ],
    createDefaults: { version: 1, is_active: false },
  },
];

export function getResourceBySlug(slug: string): ResourceConfig | undefined {
  return adminResources.find((r) => r.slug === slug);
}

export const adminNavItems = [
  { to: "/admin", label: "Dashboard", end: true },
  ...adminResources
    .filter((r) => r.slug !== "skill-evidence")
    .map((r) => ({ to: `/admin/${r.slug}`, label: r.label, end: false })),
  { to: "/admin/leads", label: "Leads", end: false },
  { to: "/admin/gaps", label: "Content Gaps", end: false },
  { to: "/admin/settings", label: "Settings", end: false },
];
