import { describe, expect, it } from "vitest";

import { calculateEvm } from "../evm";

describe("calculateEvm — parity with Python domain", () => {
  it("healthy case", () => {
    const r = calculateEvm({
      bac: 1000,
      plannedPercent: 0.5,
      actualPercent: 0.5,
      actualCost: 500,
    });
    expect(r.pv).toBe(500);
    expect(r.ev).toBe(500);
    expect(r.cpi).toBe(1);
    expect(r.spi).toBe(1);
    expect(r.costStatus).toBe("ON_BUDGET");
    expect(r.scheduleStatus).toBe("ON_SCHEDULE");
  });

  it("over and behind", () => {
    const r = calculateEvm({
      bac: 1000,
      plannedPercent: 0.6,
      actualPercent: 0.4,
      actualCost: 500,
    });
    expect(r.pv).toBe(600);
    expect(r.ev).toBe(400);
    expect(r.cpi).toBeCloseTo(0.8, 6);
    expect(r.spi).toBeCloseTo(0.666666666, 6);
    expect(r.costStatus).toBe("OVER_BUDGET");
    expect(r.scheduleStatus).toBe("BEHIND_SCHEDULE");
  });

  it("AC=0 yields null CPI", () => {
    const r = calculateEvm({
      bac: 1000,
      plannedPercent: 0.2,
      actualPercent: 0,
      actualCost: 0,
    });
    expect(r.cpi).toBeNull();
    expect(r.eac).toBeNull();
    expect(r.costStatus).toBe("NOT_STARTED");
  });

  it("PV=0 yields null SPI", () => {
    const r = calculateEvm({
      bac: 1000,
      plannedPercent: 0,
      actualPercent: 0.1,
      actualCost: 50,
    });
    expect(r.spi).toBeNull();
    expect(r.scheduleStatus).toBe("NOT_PLANNED");
  });
});
