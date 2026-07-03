import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router";

import { ProtectedRoute } from "@/components/ProtectedRoute";
import { PublicLayout } from "@/layouts/PublicLayout";
import { HomePage } from "@/pages/HomePage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { SystemPage } from "@/pages/SystemPage";
import { StatsPage } from "@/pages/StatsPage";

const ProjectPage = lazy(() =>
  import("@/pages/ProjectPage").then((m) => ({ default: m.ProjectPage })),
);
const BlogIndexPage = lazy(() =>
  import("@/pages/BlogIndexPage").then((m) => ({ default: m.BlogIndexPage })),
);
const BlogPostPage = lazy(() =>
  import("@/pages/BlogPostPage").then((m) => ({ default: m.BlogPostPage })),
);
const LoginPage = lazy(() => import("@/pages/LoginPage").then((m) => ({ default: m.LoginPage })));
const AdminLayout = lazy(() =>
  import("@/layouts/AdminLayout").then((m) => ({ default: m.AdminLayout })),
);
const AdminDashboardPage = lazy(() =>
  import("@/pages/AdminDashboardPage").then((m) => ({ default: m.AdminDashboardPage })),
);
const SiteSettingsPage = lazy(() =>
  import("@/pages/admin/SiteSettingsPage").then((m) => ({ default: m.SiteSettingsPage })),
);
const LeadsPage = lazy(() =>
  import("@/pages/admin/LeadsPage").then((m) => ({ default: m.LeadsPage })),
);
const ContentGapsPage = lazy(() =>
  import("@/pages/admin/ContentGapsPage").then((m) => ({ default: m.ContentGapsPage })),
);
const AdminResourcePage = lazy(() =>
  import("@/pages/admin/AdminResourcePage").then((m) => ({ default: m.AdminResourcePage })),
);

function PageFallback() {
  return <p className="py-24 text-center text-muted-foreground">Loading…</p>;
}

export default function App() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route index element={<HomePage />} />
        <Route
          path="projects/:slug"
          element={
            <Suspense fallback={<PageFallback />}>
              <ProjectPage />
            </Suspense>
          }
        />
        <Route
          path="blog"
          element={
            <Suspense fallback={<PageFallback />}>
              <BlogIndexPage />
            </Suspense>
          }
        />
        <Route
          path="blog/:slug"
          element={
            <Suspense fallback={<PageFallback />}>
              <BlogPostPage />
            </Suspense>
          }
        />
        <Route path="system" element={<SystemPage />} />
        <Route path="stats" element={<StatsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
      <Route
        path="/admin/login"
        element={
          <Suspense fallback={<PageFallback />}>
            <LoginPage />
          </Suspense>
        }
      />
      <Route element={<ProtectedRoute />}>
        <Route
          path="/admin"
          element={
            <Suspense fallback={<PageFallback />}>
              <AdminLayout />
            </Suspense>
          }
        >
          <Route
            index
            element={
              <Suspense fallback={<PageFallback />}>
                <AdminDashboardPage />
              </Suspense>
            }
          />
          <Route
            path="settings"
            element={
              <Suspense fallback={<PageFallback />}>
                <SiteSettingsPage />
              </Suspense>
            }
          />
          <Route
            path="leads"
            element={
              <Suspense fallback={<PageFallback />}>
                <LeadsPage />
              </Suspense>
            }
          />
          <Route
            path="gaps"
            element={
              <Suspense fallback={<PageFallback />}>
                <ContentGapsPage />
              </Suspense>
            }
          />
          <Route
            path=":resource"
            element={
              <Suspense fallback={<PageFallback />}>
                <AdminResourcePage />
              </Suspense>
            }
          />
        </Route>
      </Route>
    </Routes>
  );
}
