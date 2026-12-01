# Status

Phases 1–4 complete: the backend seeds 25 claims into SQLite and exposes the
queue, claim details, policy wording, handlers, and read-only instructions.
It validates decisions, requires sign-off over $1,000, and simulates payments once.
The LangChain agent reads one claim through the API and records a decision;
the backend tracks run progress and supports retries. The dashboard displays
the claims queue, evidence, decisions, and read-only instructions.

Run `npm run dev` for the local server and dashboard. `npm run check` passed.
