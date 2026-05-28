import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatusBadge } from "../StatusBadge";

describe("StatusBadge", () => {
  it("renders the message", () => {
    render(<StatusBadge status="OVER_BUDGET" message="Sobre presupuesto" />);
    expect(screen.getByText("Sobre presupuesto")).toBeInTheDocument();
  });
});
