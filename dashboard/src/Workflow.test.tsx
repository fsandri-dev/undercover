import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { Actions, ActivityLog } from "./Workflow";
import { type Detail } from "./api";

const path = "claims/CLM-1001";
const waiting = {
  state: "waiting",
  decision: null,
  paid_at: null,
} as Detail;
const approved: Detail = {
  ...waiting,
  state: "decided",
  decision: {
    outcome: "approve",
    payout_cents: 125000,
    explanation: "Covered.",
    policy_section: "3",
  },
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("starts a run and displays a request failure", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValue(new Response(null, { status: 409 }));
  vi.stubGlobal("fetch", fetcher);
  render(<Actions path={path} detail={waiting} />);
  fireEvent.click(screen.getByRole("button", { name: "Run agent" }));
  expect(await screen.findByRole("alert")).toBeDefined();
  expect(fetcher).toHaveBeenCalledWith(`/api/${path}/run`, { method: "POST" });
});

it("requires a handler then sends sign-off followed by the exact payment", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValueOnce(Response.json([{ id: "HND-01", name: "Dana" }]))
    .mockResolvedValue(new Response(null, { status: 204 }));
  vi.stubGlobal("fetch", fetcher);
  render(
    <Actions
      path={path}
      detail={{ ...approved, state: "waiting_for_sign_off" }}
    />,
  );
  const confirm = screen.getByRole<HTMLButtonElement>("button", {
    name: "Confirm sign-off",
  });
  expect(confirm.disabled).toBe(true);
  await screen.findByRole("option", { name: "Dana" });
  fireEvent.change(screen.getByLabelText("Handler"), {
    target: { value: "HND-01" },
  });
  fireEvent.click(confirm);
  await waitFor(() => {
    expect(fetcher).toHaveBeenCalledTimes(3);
  });
  const headers = { "Content-Type": "application/json" };
  expect(fetcher).toHaveBeenNthCalledWith(2, `/api/${path}/sign-off`, {
    method: "POST",
    headers,
    body: JSON.stringify({ handler_id: "HND-01" }),
  });
  expect(fetcher).toHaveBeenNthCalledWith(3, `/api/${path}/payment`, {
    method: "POST",
    headers,
    body: JSON.stringify({ amount_cents: 125000 }),
  });
});

it("retries payment without starting another run", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValue(new Response(null, { status: 503 }));
  vi.stubGlobal("fetch", fetcher);
  render(<Actions path={path} detail={approved} />);
  fireEvent.click(
    screen.getByRole("button", { name: "Retry simulated payment" }),
  );
  expect(await screen.findByText(/Could not record payment/)).toBeDefined();
  expect(fetcher).toHaveBeenCalledExactlyOnceWith(`/api/${path}/payment`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ amount_cents: 125000 }),
  });
});

it("displays timestamped activity", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(
        Response.json([
          { id: 1, timestamp: "2026-06-20T13:00:00Z", message: "Claim loaded" },
        ]),
      ),
  );
  render(<ActivityLog path={path} />);
  expect(await screen.findByRole("listitem")).toBeDefined();
  expect(screen.getByText(/Claim loaded/)).toBeDefined();
});
