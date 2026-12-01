import { useState } from "react";
import { type Detail, money, post, useRead } from "./api";

export const pollInterval = 400;

export function ActivityLog({ path }: { readonly path: string }) {
  const { data, error } = useRead("activity", `${path}/activity`, pollInterval);
  return (
    <section className="panel" aria-label="Agent activity">
      <h2>Agent activity</h2>
      {error && <p role="alert">Could not load activity.</p>}
      {!error && data?.length === 0 && <p>No activity yet.</p>}
      {data && data.length > 0 && (
        <ol aria-live="polite">
          {data.map((event) => (
            <li key={event.id}>
              <time dateTime={event.timestamp}>
                {new Date(event.timestamp).toLocaleTimeString("en-US")}
              </time>{" "}
              {event.message}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

function SignOffControls({
  amount,
  busy,
  confirm,
}: {
  readonly amount: number;
  readonly busy: boolean;
  readonly confirm: (handler: string) => Promise<void>;
}) {
  const handlers = useRead("handlers");
  const [handler, setHandler] = useState("");
  return (
    <div className="controls">
      <p>Confirm the simulated payout of {money(amount)}.</p>
      {handlers.error && <p role="alert">Could not load handlers.</p>}
      <label>
        Handler{" "}
        <select
          value={handler}
          onChange={(event) => {
            setHandler(event.target.value);
          }}
        >
          <option value="">Select a handler</option>
          {handlers.data?.map((row) => (
            <option key={row.id} value={row.id}>
              {row.name}
            </option>
          ))}
        </select>
      </label>
      <button disabled={!handler || busy} onClick={() => void confirm(handler)}>
        Confirm sign-off
      </button>
    </div>
  );
}

export function Actions({
  path,
  detail,
}: {
  readonly path: string;
  readonly detail: Detail;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const amount = detail.decision?.payout_cents ?? 0;
  const pay = () => post(`${path}/payment`, { amount_cents: amount });

  async function act(action: () => Promise<void>, message: string) {
    setBusy(true);
    setError("");
    try {
      await action();
    } catch {
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function signOff(handler: string) {
    await post(`${path}/sign-off`, { handler_id: handler });
    await pay();
  }

  return (
    <>
      {detail.state === "waiting" && (
        <button
          disabled={busy}
          onClick={() =>
            void act(() => post(`${path}/run`), "Could not start the agent.")
          }
        >
          Run agent
        </button>
      )}
      {detail.state === "waiting_for_sign_off" && (
        <SignOffControls
          amount={amount}
          busy={busy}
          confirm={(handler) =>
            act(
              () => signOff(handler),
              "Could not complete sign-off and payment. Check the current status.",
            )
          }
        />
      )}
      {detail.state === "decided" &&
        detail.decision?.outcome === "approve" &&
        !detail.paid_at && (
          <button
            disabled={busy}
            onClick={() =>
              void act(
                pay,
                "Could not record payment. Check the current status.",
              )
            }
          >
            Retry simulated payment
          </button>
        )}
      {error && <p role="alert">{error}</p>}
    </>
  );
}
