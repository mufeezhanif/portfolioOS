import { Helmet } from "react-helmet-async";

interface MetaTagsProps {
  title: string;
  description?: string;
  path?: string;
  domain?: string;
}

export function MetaTags({
  title,
  description,
  path = "",
  domain = "mufeezhanif.dev",
}: MetaTagsProps) {
  const url = `https://${domain}${path}`;
  const desc =
    description ??
    "Backend engineer building reliable APIs, streaming systems, and AI infrastructure.";

  return (
    <Helmet>
      <title>{title}</title>
      <meta name="description" content={desc} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={desc} />
      <meta property="og:url" content={url} />
      <meta property="og:type" content="website" />
      <link rel="canonical" href={url} />
    </Helmet>
  );
}
