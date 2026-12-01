import { type ReactNode } from "react";
import { type Detail, type State, labels, money, useRead } from "./api";
import { Actions, ActivityLog, pollInterval } from "./Workflow";
import "./style.css";

function Page({ children }: { readonly children: ReactNode }) {
  return (
    <>
      <header>
        <nav className="shell" aria-label="Main navigation">
          <a className="brand" href="/">
            UnderCover<span>.</span>
          </a>
          <a href="/">Claims</a>
          <a href="/instructions">Agent instructions</a>
        </nav>
      </header>
      <main className="shell">{children}</main>
    </>
  );
}

export function Badge({ state }: { readonly state: State }) {
  return <span className={`badge ${state}`}>{labels[state]}</span>;
}

function Queue() {
  const { data, error } = useRead("claims");
  return (
    <>
      <p className="eyebrow">Claims operations</p>
      <h1>Claims queue</h1>
      <p className="intro">
        Review travel claims and follow the UnderCover Agent’s decisions.
      </p>
      {error && <p role="alert">Could not load the claims queue.</p>}
      {!data && !error && <p role="status">Loading claims…</p>}
      {data?.length === 0 && <p>No claims in the queue.</p>}
      {data && data.length > 0 && (
        <section className="panel" aria-label="Queue">
          <h2>
            All claims <span className="count">{data.length}</span>
          </h2>
          <ul className="queue">
            {data.map((row) => (
              <li key={row.id}>
                <a className="queue-row" href={`/claims/${row.id}`}>
                  <span>
                    <small className="mono">{row.id}</small>
                    <strong>{row.summary}</strong>
                  </span>
                  <span className="mono amount">{money(row.amount_cents)}</span>
                  <Badge state={row.state} />
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}

const outcomes = {
  approve: "Approved",
  decline: "Declined",
  refer: "Referred for follow-up",
};

function DecisionSummary({ detail }: { readonly detail: Detail }) {
  const { decision, paid_at, signed_at, handler_id } = detail;
  return (
    <section className="panel">
      <h2>Decision</h2>
      {!decision ? (
        <p>No decision yet.</p>
      ) : (
        <>
          <h3>{outcomes[decision.outcome]}</h3>
          <p>{decision.explanation}</p>
          <p>Policy section {decision.policy_section}</p>
          {decision.outcome === "approve" && (
            <>
              <p>
                Approved payout:{" "}
                <strong className="mono">{money(decision.payout_cents)}</strong>
              </p>
              <p>
                Payment: {paid_at ? "Simulated payment recorded" : "Not paid"}
              </p>
            </>
          )}
          {signed_at && (
            <p>
              Signed off by {handler_id} on{" "}
              <time dateTime={signed_at}>
                {new Date(signed_at).toLocaleString("en-US")}
              </time>
            </p>
          )}
        </>
      )}
    </section>
  );
}

function Evidence({ detail }: { readonly detail: Detail }) {
  const { claim, customer, policy, plan, add_ons } = detail;
  return (
    <div className="evidence">
      <section className="panel">
        <h2>Customer story</h2>
        <p>{claim.story}</p>
        <p>
          {claim.incident_location} · Incident:{" "}
          <time>{claim.incident_date}</time> · Filed:{" "}
          <time>{claim.submitted_on}</time>
        </p>
        <h3>Items claimed</h3>
        <ul>
          {claim.items.map((item, index) => (
            <li key={`${item.description}-${String(index)}`}>
              {item.description} —{" "}
              <span className="mono">{money(item.amount)}</span>
            </li>
          ))}
        </ul>
        <h3>Supporting documents</h3>
        {claim.documents.map((doc) => (
          <details key={doc.name}>
            <summary>{doc.name}</summary>
            <p>{doc.content}</p>
          </details>
        ))}
      </section>
      <section className="panel">
        <h2>Policy and customer</h2>
        <p>
          <strong>{plan.name}</strong> ·{" "}
          <span className="mono">{policy.policy_id}</span>
        </p>
        <p>
          {policy.trip.destination} · <time>{policy.trip.departs_on}</time> to{" "}
          <time>{policy.trip.returns_on}</time>
        </p>
        <p>
          Purchased <time>{policy.purchased_on}</time> · {policy.status} · Trip
          cost: {money(policy.trip.trip_cost)}
        </p>
        <p>Travelers: {policy.travelers.join(", ")}</p>
        <p>
          Add-ons:{" "}
          {add_ons.length
            ? add_ons.map((item) => item.name).join(", ")
            : "None"}
        </p>
        <p>
          {customer.name} · {customer.email} · {customer.phone}
        </p>
        <h3>Claim history</h3>
        {customer.previous_claims.length ? (
          <ul>
            {customer.previous_claims.map((past) => (
              <li key={past.claim_id}>
                {past.filed_on} — {past.summary} ({past.outcome},{" "}
                {money(past.amount_paid)} paid)
              </li>
            ))}
          </ul>
        ) : (
          <p>No previous claims.</p>
        )}
      </section>
    </div>
  );
}

function ClaimPage({ id }: { readonly id: string }) {
  const path = `claims/${encodeURIComponent(id)}`;
  const { data, error } = useRead("claim", path, pollInterval);
  if (error && !data) return <p role="alert">Could not load this claim.</p>;
  if (!data) return <p role="status">Loading claim…</p>;
  return (
    <>
      <p className="eyebrow">
        <a href="/">Claims queue</a> / <span className="mono">{id}</span>
      </p>
      <h1>{data.claim.summary}</h1>
      <div className="meta">
        <Badge state={data.state} />
        <span className="mono">{money(data.claim.amount_claimed)} claimed</span>
      </div>
      {error && <p role="alert">Could not refresh this claim. Retrying…</p>}
      <Actions path={path} detail={data} />
      <DecisionSummary detail={data} />
      <ActivityLog path={path} />
      <Evidence detail={data} />
    </>
  );
}

function Instructions() {
  const { data, error } = useRead("agent/instructions");
  return (
    <>
      <p className="eyebrow">UnderCover Agent</p>
      <h1>Agent instructions</h1>
      <p className="intro">Read-only guidance used to review a claim.</p>
      {error && <p role="alert">Could not load agent instructions.</p>}
      {!data && !error && <p role="status">Loading instructions…</p>}
      {data && <pre className="panel">{data.text}</pre>}
    </>
  );
}

export function App() {
  const path = location.pathname;
  const id = /^\/claims\/([^/]+)$/.exec(path)?.[1];
  if (id)
    return (
      <Page>
        <ClaimPage id={id} />
      </Page>
    );
  return <Page>{path === "/instructions" ? <Instructions /> : <Queue />}</Page>;
}
