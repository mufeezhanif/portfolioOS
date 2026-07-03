import { Outlet, Link } from "react-router";
import { useQuery } from "@tanstack/react-query";

import { fetchBudgetStatus } from "@/api/ops";
import { AdminSidebar } from "@/components/admin/AdminSidebar";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/contexts/AuthContext";

export function AdminLayout() {
  const { logout } = useAuth();
  const { data: budget } = useQuery({
    queryKey: ["admin", "budget"],
    queryFn: fetchBudgetStatus,
    refetchInterval: 60_000,
  });

  return (
    <div className="flex min-h-screen">
      <AdminSidebar />
      <div className="flex min-h-screen flex-1 flex-col">
        {budget?.degraded ? (
          <div className="bg-destructive/15 px-6 py-2 text-center text-sm text-destructive">
            AI budget exceeded ({budget.percent_used}%) — public chat in degraded mode. Admin agents still work.
          </div>
        ) : budget?.level === "warning" ? (
          <div className="bg-orange-500/15 px-6 py-2 text-center text-sm text-orange-200">
            AI budget at {budget.percent_used}% — consider raising cap or reducing usage.
          </div>
        ) : null}
        <header className="flex items-center justify-between border-b px-6 py-3">
          <p className="text-sm text-muted-foreground">Content management</p>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" asChild>
              <Link to="/">View site</Link>
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                void logout();
              }}
            >
              Log out
            </Button>
          </div>
        </header>
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
