import { useEffect, useState } from "react";

export const labels = {
  waiting: "Waiting",
  in_progress: "In progress",
  waiting_for_sign_off: "Waiting for sign-off",
  decided: "Decided",
};

export type State = keyof typeof labels;
export interface Summary {
  id: string;
  summary: string;
  kind: string;
  submitted_on: string;
  amount_cents: number;
  state: State;
}
export interface Detail {
  state: State;
  handler_id: string | null;
  signed_at: string | null;
  paid_at: string | null;
  decision: {
    outcome: "approve" | "decline" | "refer";
    payout_cents: number;
    explanation: string;
    policy_section: string;
  } | null;
  claim: {
    claim_id: string;
    summary: string;
    story: string;
    claim_type: string;
    incident_date: string;
    incident_location: string;
    submitted_on: string;
    amount_claimed: number;
    items: { description: string; category: string; amount: number }[];
    documents: { name: string; type: string; content: string }[];
  };
  customer: {
    name: string;
    email: string;
    phone: string;
    previous_claims: {
      claim_id: string;
      filed_on: string;
      summary: string;
      outcome: string;
      amount_paid: number;
    }[];
  };
  policy: {
    policy_id: string;
    purchased_on: string;
    status: string;
    travelers: string[];
    trip: {
      destination: string;
      departs_on: string;
      returns_on: string;
      trip_cost: number;
    };
  };
  plan: { name: string };
  add_ons: { name: string; effect: string }[];
}

const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

export function money(cents: number) {
  return usd.format(cents / 100);
}

export async function read(path: string): Promise<unknown> {
  const response = await fetch(`/api/${path}`);
  if (!response.ok) throw new Error("Could not load this page.");
  return response.json();
}

interface Pages {
  claims: Summary[];
  "agent/instructions": { text: string };
  handlers: Handler[];
  activity: Activity[];
  claim: Detail;
}

export interface Handler {
  id: string;
  name: string;
}

export interface Activity {
  id: number;
  timestamp: string;
  message: string;
}

export async function post(path: string, body?: object): Promise<void> {
  const response = await fetch(`/api/${path}`, {
    method: "POST",
    ...(body && {
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  });
  if (!response.ok) throw new Error("Could not complete the request.");
}

export function useRead<Path extends keyof Pages>(
  key: Path,
  path: string = key,
  interval = 0,
) {
  const [data, setData] = useState<Pages[Path]>();
  const [error, setError] = useState(false);
  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function refresh() {
      try {
        const value = await read(path);
        if (active) {
          setData(value as Pages[Path]);
          setError(false);
        }
      } catch {
        if (active) setError(true);
      }
      if (active && interval)
        timer = setTimeout(() => void refresh(), interval);
    }
    void refresh();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [path, interval]);
  return { data, error };
}
