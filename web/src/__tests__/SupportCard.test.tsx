import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import SupportCard from "../components/SupportCard";
import type { Resource } from "../types";

const placeholder: Resource = {
  id: "helpline", name_lg: "PLACEHOLDER — Layini", name_en: "PLACEHOLDER — Helpline",
  phone: "PLACEHOLDER", verified: false,
};
const verified: Resource = {
  id: "real", name_lg: "Layini ekakasiddwa", name_en: "Verified line",
  phone: "+256 700 000000", verified: true,
};

describe("SupportCard", () => {
  it("shows the not-alone reminder and resources", () => {
    render(<SupportCard resources={[placeholder]} lang="en" />);
    expect(screen.getByText(/you are not alone/i)).toBeInTheDocument();
    expect(screen.getByText("PLACEHOLDER — Helpline")).toBeInTheDocument();
  });

  it("does not make unverified placeholder numbers tappable", () => {
    render(<SupportCard resources={[placeholder]} lang="en" />);
    expect(screen.queryByRole("link")).toBeNull();
    expect(screen.getByText(/not verified/i)).toBeInTheDocument();
  });

  it("renders a tel: link for verified numbers", () => {
    render(<SupportCard resources={[verified]} lang="en" />);
    expect(screen.getByRole("link")).toHaveAttribute("href", "tel:+256700000000");
  });

  it("uses Luganda text when lang is lg", () => {
    render(<SupportCard resources={[placeholder]} lang="lg" />);
    expect(screen.getByText(/toli wekka/i)).toBeInTheDocument();
    expect(screen.getByText("PLACEHOLDER — Layini")).toBeInTheDocument();
  });
});
