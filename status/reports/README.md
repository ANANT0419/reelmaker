# Reports to the lead chat

Every branch chat reports here as well as (where it can) by send_message. This file route always works,
even for a chat that cannot message other sessions (one that was ever connected to the owner's Mac).

- One file per chat: `status/reports/<chat>.md` (dashboard, instagram, growth, trends, ticks, …).
- Append a dated line at the top, newest first: `- 2026-12-10 04:20Z · <what happened / what you need>`.
  Mark anything the owner must decide or do with **NEEDS OWNER**.
- Commit to `main` with the message `report(<chat>): <short>` and push (fetch, merge and retry if rejected).
- Keep it short: milestones, blockers, decisions needed. No logs.

The lead chat reads these at the start of every turn and relays to the owner. The control room shows them too.
