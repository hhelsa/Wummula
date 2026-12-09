import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import Chat from "../screens/Chat";

afterEach(() => vi.restoreAllMocks());

describe("Chat crisis handling", () => {
  it("shows the support card inline when the backend flags crisis", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({
        reply: "Toli wekka.", crisis: true, crisis_source: "keyword", disclaimer: null, fallback: false,
        retrieval_matched: false,
        resources: [{ id: "h", name_lg: "PLACEHOLDER", name_en: "PLACEHOLDER helpline", phone: "PLACEHOLDER", verified: false }],
      }), { status: 200 }),
    );
    render(<Chat lang="en" mood={null} onSavedReflection={() => {}} onNewChat={() => {}} />);
    await userEvent.type(screen.getByLabelText(/type here/i), "Njagala okwetta{Enter}");
    expect(await screen.findByRole("region", { name: /support is available/i })).toBeInTheDocument();
    expect(screen.getByText("PLACEHOLDER helpline")).toBeInTheDocument();
  });

  it("shows a friendly error with retry when the API fails", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("offline"));
    render(<Chat lang="en" mood={null} onSavedReflection={() => {}} onNewChat={() => {}} />);
    await userEvent.type(screen.getByLabelText(/type here/i), "Oli otya{Enter}");
    expect(await screen.findByText(/couldn't reach wummula/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /try again/i })).toBeInTheDocument();
  });
});
