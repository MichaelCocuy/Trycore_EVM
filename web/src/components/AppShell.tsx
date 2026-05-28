import { LayoutDashboard } from "lucide-react";
import { Link, Outlet } from "react-router-dom";

import { ThemeToggle } from "./ThemeToggle";

export function AppShell() {
  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      <aside className="md:w-56 md:border-r md:border-slate-200 dark:md:border-slate-800 p-4 md:p-6">
        <Link to="/projects" className="flex items-center gap-2 text-lg font-semibold">
          <LayoutDashboard size={20} /> Trycore EVM
        </Link>
        <nav className="mt-6 flex md:flex-col gap-3">
          <Link to="/projects" className="text-sm text-slate-600 hover:text-slate-900 dark:text-slate-300">
            Proyectos
          </Link>
        </nav>
      </aside>
      <div className="flex-1 flex flex-col">
        <header className="flex justify-end p-4 border-b border-slate-200 dark:border-slate-800">
          <ThemeToggle />
        </header>
        <main className="flex-1 p-4 md:p-8 max-w-6xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
