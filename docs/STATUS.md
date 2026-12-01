# Status

The local claims pilot is implemented. It seeds 25 claims into SQLite,
records decisions and activity, enforces sign-off above $1,000, and prevents
duplicate simulated payments.

## Run and demo

1. Run `uv sync` and `npm install` from the repository root.
2. Set `OPENROUTER_API_KEY` in `.env` for model runs. Use `MODEL_NAME` to
   override the default `openai/gpt-6-luna` with low reasoning effort.
3. Run `npm run dev` and open [the dashboard](http://localhost:5173). Open a
   waiting claim, select **Run agent**, and review the activity, decision,
   explanation, and policy citation. For a payout over $1,000, select a handler
   and confirm sign-off; never enter real payment details.

The database defaults to `undercover.sqlite3`. Set `UNDERCOVER_DB` to a new
file path for a fresh queue. This is a local, single-server pilot with no
sign-in, claims manual, real payment, or messages to customers.

## Verified workflow

`npm run check` passed: 24 Python tests, 10 dashboard tests, and 6 Playwright
tests. Playwright MCP also verified the queue, claim details, read-only
instructions, narrow layouts, live activity, and sign-off through payment.
Tests used stubs, not OpenRouter. Setup and commands were exercised on macOS;
Windows was not tested directly.

## Accuracy review

The queue is for development. For a later held-out review, freeze the
instructions, policy version, and model settings first. Keep reference
decisions outside the agent; compare only after recording its results.
Report counts and denominators for:

- Decision agreement: matching outcomes divided by all evaluated claims.
- Exact payout agreement: matching amounts in cents divided by claims both
  the agent and the handler approved.
- Straight-through rate: claims decided without referral or sign-off, and
  paid if approved, divided by all evaluated claims.
- A separate breakdown of cases that require the excluded claims manual.

Agree on acceptance targets with claims operations before claiming parity.
No scored evaluation was run and `data/evals/` was not opened.
