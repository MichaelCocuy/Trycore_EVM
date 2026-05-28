export type CostStatus = "UNDER_BUDGET" | "ON_BUDGET" | "OVER_BUDGET" | "NOT_STARTED";
export type ScheduleStatus = "AHEAD_OF_SCHEDULE" | "ON_SCHEDULE" | "BEHIND_SCHEDULE" | "NOT_PLANNED";

export interface Evm {
  pv: string;
  ev: string;
  cv: string;
  sv: string;
  cpi: string | null;
  spi: string | null;
  eac: string | null;
  vac: string | null;
  cost_status: CostStatus;
  cost_message: string;
  schedule_status: ScheduleStatus;
  schedule_message: string;
}

export interface ProjectSummary {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail extends ProjectSummary {
  evm: Evm;
  activity_count: number;
}

export interface Activity {
  id: string;
  project_id: string;
  name: string;
  bac: string;
  planned_percent: string;
  actual_percent: string;
  actual_cost: string;
  created_at: string;
  updated_at: string;
  evm: Evm;
}
