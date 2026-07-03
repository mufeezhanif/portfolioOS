import { useQuery } from "@tanstack/react-query";
import { AnimatePresence, motion } from "framer-motion";
import { lazy, Suspense, useEffect } from "react";
import { Link, Outlet, useLocation } from "react-router";

import { fetchPublicConfig } from "@/api/public";
import { initAnalytics } from "@/lib/analytics";

const ChatWidget = lazy(() =>
  import("@/features/public/components/ChatWidget").then((m) => ({ default: m.ChatWidget })),
);

export function PublicLayout() {
  const location = useLocation();
  const { data: config } = useQuery({
    queryKey: ["public", "config"],
    queryFn: fetchPublicConfig,
    staleTime: 60_000,
  });

  useEffect(() => {
    initAnalytics();
  }, []);

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-40 border-b border-border/60 bg-background/80 backdrop-blur-md">
        <div className="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-4">
          <Link to="/" className="text-lg font-semibold tracking-tight">
            {config?.site_name ?? "Portfolio"}
          </Link>
          <nav className="flex items-center gap-6 text-sm">
            <a href="/#projects" className="text-muted-foreground hover:text-foreground">
              Work
            </a>
            <Link to="/blog" className="text-muted-foreground hover:text-foreground">
              Blog
            </Link>
            <Link to="/system" className="text-muted-foreground hover:text-foreground">
              System
            </Link>
            <Link to="/stats" className="text-muted-foreground hover:text-foreground">
              Stats
            </Link>
            <a href="/#contact" className="text-muted-foreground hover:text-foreground">
              Contact
            </a>
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-6xl flex-1 px-6">
        <AnimatePresence mode="wait">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
          >
            <Outlet />
          </motion.div>
        </AnimatePresence>
      </main>
      <footer className="mt-16 bg-ink text-ink-foreground">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-10 px-6 py-16">
          <div className="flex flex-col gap-8 md:flex-row md:justify-between">
            <p className="max-w-sm text-2xl font-semibold leading-tight tracking-tight">
              Scaling ideas into systems that ship.
            </p>
            <div className="flex flex-wrap gap-10 text-sm">
              <div className="flex flex-col gap-2">
                <p className="text-xs uppercase tracking-widest text-ink-foreground/50">
                  Quick links
                </p>
                <a href="/#projects" className="hover:underline">
                  Work
                </a>
                <Link to="/blog" className="hover:underline">
                  Blog
                </Link>
                <a href="/#contact" className="hover:underline">
                  Contact
                </a>
              </div>
              <div className="flex flex-col gap-2">
                <p className="text-xs uppercase tracking-widest text-ink-foreground/50">Contact</p>
                {config?.footer_badge !== false ? (
                  <a
                    href={config?.footer_badge_url ?? "https://github.com/mufeezhanif/portfolioos"}
                    className="hover:underline"
                    target="_blank"
                    rel="noreferrer"
                  >
                    Powered by PortfolioOS
                  </a>
                ) : null}
                <p>
                  © {new Date().getFullYear()} {config?.site_name ?? "Portfolio"}
                </p>
              </div>
            </div>
          </div>
          <p className="select-none text-[18vw] font-bold uppercase leading-[0.75] tracking-tighter text-ink-foreground/10 md:text-[14vw]">
            {(config?.site_name ?? "Portfolio").split(" ")[0]}
          </p>
        </div>
      </footer>
      <Suspense fallback={null}>
        <ChatWidget />
      </Suspense>
    </div>
  );
}
