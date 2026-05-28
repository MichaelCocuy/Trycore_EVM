import { describe, expect, it } from "vitest";
import { formatIndex, formatMoney, formatPercent } from "../format";

describe("formatMoney", () => {
  it("returns dash for null/undefined", () => {
    expect(formatMoney(null)).toBe("—");
    expect(formatMoney(undefined)).toBe("—");
  });
  it("formats numbers as USD currency", () => {
    expect(formatMoney(1000)).toContain("1");
  });
});

describe("formatPercent", () => {
  it("multiplies by 100 and adds %", () => {
    expect(formatPercent("0.5")).toBe("50.0%");
  });
  it("returns dash for null", () => {
    expect(formatPercent(null)).toBe("—");
  });
});

describe("formatIndex", () => {
  it("returns dash for null cpi", () => {
    expect(formatIndex(null)).toBe("—");
  });
  it("rounds to 2 decimals", () => {
    expect(formatIndex("0.7273")).toBe("0.73");
  });
});
