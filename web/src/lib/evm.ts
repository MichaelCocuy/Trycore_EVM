export type CostStatus = "UNDER_BUDGET" | "ON_BUDGET" | "OVER_BUDGET" | "NOT_STARTED";
export type ScheduleStatus =
  | "AHEAD_OF_SCHEDULE"
  | "ON_SCHEDULE"
  | "BEHIND_SCHEDULE"
  | "NOT_PLANNED";

export interface EvmResult {
  pv: number;
  ev: number;
  cv: number;
  sv: number;
  cpi: number | null;
  spi: number | null;
  eac: number | null;
  vac: number | null;
  costStatus: CostStatus;
  scheduleStatus: ScheduleStatus;
}

const ATTENTION_LOWER = 0.9;
const ON_TARGET_UPPER = 1.0;

function classifyCost(cpi: number | null): CostStatus {
  if (cpi === null) return "NOT_STARTED";
  if (cpi > ON_TARGET_UPPER) return "UNDER_BUDGET";
  if (cpi >= ATTENTION_LOWER) return "ON_BUDGET";
  return "OVER_BUDGET";
}

function classifySchedule(spi: number | null): ScheduleStatus {
  if (spi === null) return "NOT_PLANNED";
  if (spi > ON_TARGET_UPPER) return "AHEAD_OF_SCHEDULE";
  if (spi >= ATTENTION_LOWER) return "ON_SCHEDULE";
  return "BEHIND_SCHEDULE";
}

function safeDivide(numerator: number, denominator: number): number | null {
  if (denominator === 0) return null;
  return numerator / denominator;
}

interface CalculateArgs {
  bac: number;
  plannedPercent: number;
  actualPercent: number;
  actualCost: number;
}

export function calculateEvm({
  bac,
  plannedPercent,
  actualPercent,
  actualCost,
}: CalculateArgs): EvmResult {
  const pv = plannedPercent * bac;
  const ev = actualPercent * bac;
  const cv = ev - actualCost;
  const sv = ev - pv;

  const cpi = safeDivide(ev, actualCost);
  const spi = safeDivide(ev, pv);

  let eac: number | null;
  let vac: number | null;
  if (cpi === null || cpi === 0) {
    eac = null;
    vac = null;
  } else {
    eac = bac / cpi;
    vac = bac - eac;
  }

  return {
    pv,
    ev,
    cv,
    sv,
    cpi,
    spi,
    eac,
    vac,
    costStatus: classifyCost(cpi),
    scheduleStatus: classifySchedule(spi),
  };
}
