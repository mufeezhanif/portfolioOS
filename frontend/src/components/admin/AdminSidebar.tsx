import { NavLink } from "react-router";

import { adminNavItems } from "@/admin/resources";
import { cn } from "@/lib/utils";

export function AdminSidebar() {
  return (
    <aside className="flex w-56 shrink-0 flex-col border-r bg-card">
      <div className="border-b px-4 py-4">
        <p className="text-sm font-semibold tracking-tight">PortfolioOS</p>
        <p className="text-xs text-muted-foreground">Admin</p>
      </div>
      <nav className="flex flex-1 flex-col gap-1 p-3">
        {adminNavItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              cn(
                "rounded-md px-3 py-2 text-sm transition-colors",
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground",
              )
            }
          >
            {item.label}
          </NavLink>
        ))}
        <NavLink
          to="/admin/skill-evidence"
          className={({ isActive }) =>
            cn(
              "mt-2 rounded-md px-3 py-2 text-xs transition-colors",
              isActive
                ? "bg-primary text-primary-foreground"
                : "text-muted-foreground hover:bg-accent hover:text-accent-foreground",
            )
          }
        >
          Skill Evidence
        </NavLink>
      </nav>
    </aside>
  );
}
