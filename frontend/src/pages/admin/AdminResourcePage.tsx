import { useParams } from "react-router";

import { getResourceBySlug } from "@/admin/resources";
import { ResourceListPage } from "@/components/admin/ResourceListPage";

export function AdminResourcePage() {
  const { resource } = useParams<{ resource: string }>();
  const config = resource ? getResourceBySlug(resource) : undefined;

  if (!config) {
    return <p className="text-sm text-destructive">Unknown admin section.</p>;
  }

  return <ResourceListPage config={config} />;
}
