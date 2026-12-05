# Secrets — GoatsPathWoollenMills.com

Status date: 2026-12-05. Inventory of credentials this project uses or will use, where each lives, and how to rotate it. No secret value is ever recorded in this file — only what it is, where it's stored, and the rotation procedure.

## Current State

As of Sprint 3 (2026-12-05), the app is wired for a Postgres `DATABASE_URL` but no credential has actually been provisioned on the VPS yet — that requires root, which the assistant session doing this work doesn't have. `scripts/provision_postgres.sh` (run manually, with `sudo`, by whoever has it) creates the role/database and writes the connection string to `/etc/goatspathwoollenmills.env`, generating the password itself so it's never typed or displayed. No other application secrets are provisioned yet; Sprint 5 is the next sprint that needs one (the SumUp API key).

## Inventory

| Secret | Purpose | Where it will live | Rotation |
|---|---|---|---|
| Postgres `DATABASE_URL` (app DB role password) | App's connection to its own `goatspathwoollenmills` database on the VPS's existing Postgres 17 cluster | `/etc/goatspathwoollenmills.env` (root:root, mode 600), created by `scripts/provision_postgres.sh`. Wired into the service via `EnvironmentFile=` in `/etc/systemd/system/goatspathwoollenmills.service` (added manually, not by the script — see the script's printed next steps). | Re-run `scripts/provision_postgres.sh` to rotate the role's password (it always regenerates), then restart the service. |
| SumUp API secret key | Server-to-server calls to create/verify checkouts | Not yet provisioned. When added: same `EnvironmentFile=` mechanism as `DATABASE_URL` above — never committed, never in `static/`/`templates/`. | Rotate from the SumUp dashboard; update the env file; `sudo systemctl restart goatspathwoollenmills`. See `docs/security/incident-response.md` for the leaked-key procedure. |
| SumUp webhook signing secret | Verifying inbound webhook authenticity (see `docs/security/threat-model.md`) | Same mechanism as above, once the webhook endpoint exists (Sprint 5). | Same as above. |
| Flask `SECRET_KEY` | Session signing — only needed once the app sets a session (e.g. admin login, Sprint 6) | Same env-var mechanism, once needed. | Rotate by regenerating and restarting; note this invalidates all existing sessions. |
| Admin credentials | `templates/login.html` exists but is unwired; no auth mechanism chosen yet (Sprint 6 open question, see `docs/project-plan.md`) | TBD — depends on the auth approach chosen. | TBD. |
| GitHub access (push/PR automation) | Git operations against `origin` (`github.com/spycebot/goats-path-woolen-mills.git`) | The existing local credential helper/SSH key already configured on this machine — sufficient for this project's needs so far. A fine-grained PAT should only be requested when something concrete actually needs one beyond that (e.g. a specific `gh api` call), scoped to this repo only, and set as an environment variable or via `gh auth login` — never pasted into a chat/agent conversation, since that persists in logs/history. | Revoke and reissue from GitHub's fine-grained token settings if ever exposed. |

## Principles

- Nothing above is stored in this repo, in `static/`, or in rendered templates.
- Env files live outside the git working tree or are explicitly gitignored (`.gitignore` already excludes `venv/`, `__pycache__/`; add any future `.env`-style file name to it when one is introduced).
- Prefer the narrowest scope available (fine-grained over classic PATs; a dedicated SumUp API key over a master account credential, if SumUp offers that distinction).
- Update this file's inventory the same sprint a new secret is introduced — don't let it drift.
