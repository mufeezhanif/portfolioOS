import { useQuery } from "@tanstack/react-query";
import { ArrowLeft } from "lucide-react";
import { Link, useParams } from "react-router";

import { fetchBlogPost } from "@/api/public";
import { MetaTags } from "@/features/public/components/MetaTags";
import { MarkdownContent } from "@/features/public/components/MarkdownContent";
import { Button } from "@/components/ui/button";

export function BlogPostPage() {
  const { slug = "" } = useParams();

  const {
    data: post,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["public", "blog", slug],
    queryFn: () => fetchBlogPost(slug),
    enabled: Boolean(slug),
  });

  if (isLoading) return <p className="py-24 text-center text-muted-foreground">Loading…</p>;
  if (isError || !post) {
    return (
      <div className="flex flex-col items-center gap-4 py-24">
        <p className="text-destructive">Post not found.</p>
        <Button variant="outline" asChild>
          <Link to="/blog">Back to blog</Link>
        </Button>
      </div>
    );
  }

  return (
    <>
      <MetaTags
        title={post.title}
        description={post.excerpt ?? undefined}
        path={`/blog/${post.slug}`}
      />
      <div className="py-8">
        <Button variant="ghost" size="sm" asChild className="-ml-2 mb-6">
          <Link to="/blog">
            <ArrowLeft className="size-4" />
            Blog
          </Link>
        </Button>
        <article className="flex flex-col gap-6">
          <header>
            <h1 className="text-3xl font-bold tracking-tight md:text-4xl">{post.title}</h1>
            {post.excerpt ? (
              <p className="mt-3 text-lg text-muted-foreground">{post.excerpt}</p>
            ) : null}
          </header>
          {post.markdown ? <MarkdownContent content={post.markdown} /> : null}
        </article>
      </div>
    </>
  );
}
