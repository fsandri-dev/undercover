import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { App } from "./App";
import { type Summary } from "./api";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  history.replaceState(null, "", "/");
});

function reply(value: unknown) {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(value)));
}

it("shows loading before the claims arrive", () => {
  vi.stubGlobal("fetch", vi.fn().mockReturnValue(new Promise(() => undefined)));
  render(<App />);
  expect(screen.getByRole("status").textContent).toBe("Loading claims…");
});

it("shows an empty queue", async () => {
  reply([]);
  render(<App />);
  expect(await screen.findByText("No claims in the queue.")).toBeDefined();
});

it("shows an error when the queue cannot load", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(new Response(null, { status: 503 })),
  );
  render(<App />);
  expect(await screen.findByRole("alert")).toBeDefined();
});

it("shows all queue labels, dollars and claim links", async () => {
  const states: Summary["state"][] = [
    "waiting",
    "in_progress",
    "waiting_for_sign_off",
    "decided",
  ];
  reply(
    states.map((state, index) => ({
      id: `CLM-100${String(index)}`,
      state,
      summary: `Claim ${String(index)}`,
      amount_cents: 125000,
    })),
  );
  render(<App />);
  expect(await screen.findAllByText("$1,250.00")).toHaveLength(4);
  for (const label of [
    "Waiting",
    "In progress",
    "Waiting for sign-off",
    "Decided",
  ]) {
    expect(screen.getByText(label)).toBeDefined();
  }
  expect(
    screen.getByRole("link", { name: /CLM-1000/ }).getAttribute("href"),
  ).toBe("/claims/CLM-1000");
});

it("shows instructions without an edit control", async () => {
  history.replaceState(null, "", "/instructions");
  reply({ text: "Read policy wording." });
  render(<App />);
  expect(await screen.findByText("Read policy wording.")).toBeDefined();
  expect(screen.queryByRole("button")).toBeNull();
});

it("shows the detail and evidence of a waiting claim", async () => {
  history.replaceState(null, "", "/claims/CLM-1001");
  reply({
    state: "waiting",
    claim: {
      summary: "Claim summary",
      story: "My flight was delayed.",
      amount_claimed: 20000,
      items: [{ description: "Hotel", amount: 20000 }],
      documents: [{ name: "Receipt", content: "Hotel receipt" }],
    },
    policy: {
      policy_id: "POL-1",
      travelers: ["Maya"],
      trip: { trip_cost: 50000 },
    },
    plan: { name: "UnderCover Premium" },
    customer: {
      name: "Maya",
      previous_claims: [
        { claim_id: "CLM-1", summary: "Baggage delay", amount_paid: 10000 },
      ],
    },
    add_ons: [],
    decision: null,
  });
  render(<App />);
  expect(await screen.findByText("No decision yet.")).toBeDefined();
  expect(screen.getByText("My flight was delayed.")).toBeDefined();
  expect(screen.getByText("UnderCover Premium")).toBeDefined();
  expect(screen.getByText(/Baggage delay/)).toBeDefined();
});
