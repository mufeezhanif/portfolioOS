import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router";

import { fetchBlogPosts } from "@/api/public";
import { MetaTags } from "@/features/public/components/MetaTags";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function BlogIndexPage() {
  const { data: posts, isLoading } = useQuery({
    queryKey: ["public", "blog"],
    queryFn: fetchBlogPosts,
  });

  return (
    <>
      <MetaTags title="Blog" path="/blog" />
      <div className="flex flex-col gap-8 py-8">
        <header>
          <h1 className="text-3xl font-bold tracking-tight">Blog</h1>
          <p className="mt-2 text-muted-foreground">Engineering deep-dives and notes.</p>
        </header>
        {isLoading ? (
          <p className="text-muted-foreground">Loading…</p>
        ) : (
          <div className="flex flex-col gap-4">
            {(posts ?? []).map((post) => (
              <Card key={post.id} className="border-border/60 bg-card/50">
                <CardHeader>
                  <CardTitle>
                    <Link to={`/blog/${post.slug}`} className="hover:text-[var(--brand)]">
                      {post.title}
                    </Link>
                  </CardTitle>
                  {post.excerpt ? (
                    <p className="text-sm text-muted-foreground">{post.excerpt}</p>
                  ) : null}
                </CardHeader>
                {post.reading_minutes ? (
                  <CardContent>
                    <p className="text-xs text-muted-foreground">{post.reading_minutes} min read</p>
                  </CardContent>
                ) : null}
              </Card>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
