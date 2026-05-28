import type { CostStatus, ScheduleStatus } from "@/types/evm";

export type Tone = "emerald" | "amber" | "red" | "slate";

export function statusTone(status: CostStatus | ScheduleStatus): Tone {
  switch (status) {
    case "UNDER_BUDGET":
    case "AHEAD_OF_SCHEDULE":
    case "ON_BUDGET":
    case "ON_SCHEDULE":
      return "emerald";
    case "OVER_BUDGET":
    case "BEHIND_SCHEDULE":
      return "red";
    case "NOT_STARTED":
    case "NOT_PLANNED":
      return "slate";
  }
}

export const toneClasses: Record<Tone, string> = {
  emerald: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200",
  amber: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200",
  red: "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-200",
  slate: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200",
};
