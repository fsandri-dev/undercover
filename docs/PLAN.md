# UnderCover claims pilot plan

Build a local pilot that lets a handler run the UnderCover Agent on the existing queue, follow its work, and review its decisions. Approvals over $1,000 wait for sign-off; all payments are simulated. No sign-in, customer messages, or claims manual. The pilot demonstrates the workflow; matching handler accuracy is a separate question that needs evidence.

## Phase 1 — Seed the claims queue and expose read APIs

Use FastAPI and SQLite as the source of truth. Seed from an explicit list of business files, and join claims to customers, history, policies, plans, and add-ons. Store amounts in integer USD cents. Seed an empty database once so restarting the app does not undo work. Serve versioned policy wording and one read-only set of agent instructions through the API. Do not mount the data directory as static files.

- [x] `GET /api/health` returns `200` and `{"status":"ok"}`. On a fresh database, `GET /api/claims` returns exactly 25 distinct claims, all `waiting`; initializing it again does not duplicate records.
- [x] `GET /api/claims/{claim_id}` returns `200` with the story, claimed items, supporting documents, customer and claim history, policy, plan, add-ons, and current workflow state. An unknown ID returns `404`.
- [x] `GET /api/policy-wording` returns the version and wording; `GET /api/agent/instructions` returns the instructions with no write operation; `GET /api/handlers` lists the three handlers by ID and display name. API tests assert unique explicit operation IDs, one-line operation docstrings, and no optional operation inputs.
- [x] Import and API tests verify that only allowlisted files are read, no held-out claims enter the queue, and neither the answer key nor the claims manual is available through the API. These tests do not open `data/evals/`.

## Phase 2 — Enforce decisions, sign-off, and simulated payment

Keep the decision (`approve`, `decline`, or `refer`) separate from the queue state (`waiting`, `in_progress`, `waiting_for_sign_off`, or `decided`) and from payment status. Record a 2–3 sentence explanation and the relevant policy section with each decision. Referrals end the agent flow as `decided`, visibly labeled as referrals for human follow-up, not as declines. Put the approval limit in the backend, not just in the agent instructions or the UI.

- [x] Backend tests drive a claim from `waiting` to `in_progress` and record each outcome through `POST /api/claims/{claim_id}/decision`. Approvals require a positive payout; declines and referrals require zero and cannot be paid. Missing reasons or unknown policy references are rejected without changing the state.
- [x] For an approval of `100000` cents, a separate `POST /api/claims/{claim_id}/payment` with that amount succeeds without sign-off. For `100001` cents, the decision is still `approve`, the state is `waiting_for_sign_off`, and calling the payment endpoint directly returns `409` with no payment recorded.
- [x] `POST /api/claims/{claim_id}/sign-off` with a known handler ID records the handler and timestamp, moves the claim to `decided`, and allows the separate payment call. Sign-off alone does not record payment. Payment for a different amount is blocked, as is sign-off on an ineligible claim. Attribution is not authentication in this pilot.
- [x] Tests show that duplicate or concurrent writes cannot record a second decision or payment. After reopening the same SQLite database, decisions, sign-offs, and simulated payments are still present. No external payment service is called.

## Phase 3 — Run the agent and record its progress

Keep the single LangChain entry point `run(claim_id, thread_id)` and the existing OpenRouter configuration: default `openai/gpt-6-luna` with low reasoning effort, or `MODEL_NAME` when set, using `OPENROUTER_API_KEY`. Give each run access to its assigned claim, policy wording, and instructions only through the backend API. Treat customer stories and documents as evidence, not instructions. Use the wording to apply coverage, exclusions, evidence requirements, limits and deductibles; refer when the evidence or wording does not settle the claim. The runner submits a validated decision and invokes the separate payment API for small approvals; it never signs off.

- [x] `POST /api/claims/{claim_id}/run` returns `202` with a run ID while the claim is `in_progress`; a simultaneous start on that claim returns `409`. Use a simple in-process runner for this local pilot, not a dispatcher.
- [x] `GET /api/claims/{claim_id}/activity` returns ordered, timestamped milestones such as claim loaded, policy wording checked, decision recorded, and payment simulated or sign-off needed. It exposes neither private model reasoning nor raw prompts.
- [x] Stub-model tests inspect the supplied inputs and exercise approve, decline, and refer, including a payout calculation pinned to a wording example. They check that the model receives the needed policy and claim history without unrelated customer contact details, the stored explanation and citation reach the API unchanged, a small approval is paid once, and a large approval remains unpaid.
- [x] Stub tests force an invalid response and a model failure: no decision or payment is invented, a readable failure milestone is recorded, and an undecided claim returns to `waiting` for retry. If payment fails after a valid decision is stored, the decision stays visible and unpaid; retry payment without rerunning the model or duplicating payment.

## Phase 4 — Build the handler dashboard

Use React, Vite and strict TypeScript for the queue, claim details, and read-only instructions. Follow `docs/BRAND.md`: use the specified fonts and colors, rounded surfaces, plain labels, and US dollar formatting. Show decision and payment separately so an approved claim is not mistaken for a paid claim.

- [x] With `npm run dev` running against a fresh database, open `/` with the Playwright MCP server. Verify that 25 claims appear, a row opens `/claims/{claim_id}`, and the detail shows the story, items, documents, customer history, policy/plan, and decision or an explicit waiting state.
- [x] In Playwright MCP, open `/instructions` and check that its text matches the API, with no edit control. Check desktop and narrow layouts for readable labels and no horizontal page overflow; queue states are recognizable without color.
- [x] Vitest covers loading, empty and error states, the four queue labels, and USD formatting (for example, `125000` cents displays as `$1,250.00`).

## Phase 5 — Connect the handler workflow end to end

Add **Run agent** to waiting claims and poll the backend for status and activity while work is in progress. For a large approval, show the amount and require a handler selection and explicit confirmation. After sign-off, the dashboard calls the separate simulated payment operation and shows the result or a retry action. Refreshing the page reads what is already stored rather than starting work again.

- [x] With a controlled stub run, use Playwright MCP to start a claim, see it move from **Waiting** to **In progress**, observe the activity list update before completion, then confirm **Decided** shows the decision, explanation, policy citation, and simulated payment where applicable.
- [x] With a stub approval above $1,000, use Playwright MCP to confirm **Waiting for sign-off** shows the exact amount and no payment. Choose a handler, confirm, and verify **Decided** shows the recorded sign-off and one simulated payment after reload.
- [x] `npm run e2e` passes against an isolated test database and stub model, covering under-limit approval, above-limit sign-off, decline, referral, and retry after a failed run. Declines and referrals show no payout or sign-off action. No test requires a key or contacts OpenRouter.

## Phase 6 — Verify the pilot and prepare the accuracy review

Document local setup and a short demo, including the distinction between simulated payment, workflow verification, and actual decision quality. Keep evaluation separate from the pilot: the queue is the development set, the held-out set is for later review, and comparisons must happen outside the agent. Freeze the instructions and model settings before a held-out run.

- [x] `uv sync` and `npm install` complete and install the pre-commit hook. `npm run dev` serves the UI and healthy API. Scripts don't require Unix-specific shell syntax; Windows execution was not tested directly.
- [x] `npm run check` exits `0`: Ruff, Pyright, pytest, Prettier, ESLint, TypeScript, Vitest, and Playwright all pass with the configured Python and TypeScript coverage thresholds of at least 80%.
- [x] The review notes define the comparison: decision agreement, exact payout agreement in cents for matching approvals, straight-through rate (decided without referral or sign-off, with payment completed for approvals), and a separate breakdown of cases that require the excluded manual. Record denominators and have claims operations agree on acceptance targets before claiming parity. Do not open `data/evals/` or run a scored evaluation without an explicit request.
- [x] The README and `docs/STATUS.md` describe how to run and demo the pilot, its limitations, and what was verified. No handler-parity claim is made from stub results.

During implementation, verify and tick each phase's criteria, update `docs/STATUS.md`, and commit before moving to the next phase. Run the full check again before handoff.
