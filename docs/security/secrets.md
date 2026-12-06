# Secrets — GoatsPathWoollenMills.com

Status date: 2026-12-05. Inventory of credentials this project uses or will use, where each lives, and how to rotate it. No secret value is ever recorded in this file — only what it is, where it's stored, and the rotation procedure.

## Current State

As of Sprint 5 (2026-12-05), the app is wired for both a Postgres `DATABASE_URL` (Sprint 3) and a SumUp `SUMUP_API_KEY`/`SUMUP_MERCHANT_CODE` pair (Sprint 5), but **neither has actually been provisioned on the VPS yet**. The Postgres role/database creation requires root, which the assistant session doing this work doesn't have (`scripts/provision_postgres.sh` is written but not run — see the Sprint 3 entry below). The SumUp credentials require an actual SumUp merchant account, which only the business owner can create/authorize — this assistant session has no way to sign up for or authenticate to a SumUp account on the user's behalf. Until both are provisioned, the homepage/gallery keep serving the static product fallback (Sprint 3/4), and any `/order/<token>/pay` attempt will show "Payment processing is temporarily unavailable" rather than crash (`app.py`'s `pay_order()` checks for both config values before calling out to SumUp at all).

## Inventory

| Secret | Purpose | Where it will live | Rotation |
|---|---|---|---|
| Postgres `DATABASE_URL` (app DB role password) | App's connection to its own `goatspathwoollenmills` database on the VPS's existing Postgres 17 cluster | `/etc/goatspathwoollenmills.env` (root:root, mode 600), created by `scripts/provision_postgres.sh`. Wired into the service via `EnvironmentFile=` in `/etc/systemd/system/goatspathwoollenmills.service` (added manually, not by the script — see the script's printed next steps). | Re-run `scripts/provision_postgres.sh` to rotate the role's password (it always regenerates), then restart the service. |
| `SUMUP_API_KEY` | Server-to-server calls to create (`POST /v0.1/checkouts`) and verify (`GET /v0.1/checkouts/{id}`) checkouts — see `sumup_client.py` | Not yet provisioned — requires a SumUp merchant account, which the business owner must create. Once issued: same `/etc/goatspathwoollenmills.env` + `EnvironmentFile=` mechanism as `DATABASE_URL` above — never committed, never in `static/`/`templates/`. Generate the key itself at the SumUp dashboard (`me.sumup.com/settings/developer`, per SumUp's docs). | Rotate from the SumUp dashboard; update the env file; `sudo systemctl restart goatspathwoollenmills`. See `docs/security/incident-response.md` for the leaked-key procedure. |
| `SUMUP_MERCHANT_CODE` | Identifies which SumUp merchant account a checkout is created under (required field on every `POST /v0.1/checkouts` call) | Not a secret in the sensitive-credential sense (it's a merchant identifier, not a bearer credential), but provisioned the same way as `SUMUP_API_KEY` above for consistency, since it's only known once the account exists. | N/A — doesn't need rotation, only updating if the merchant account ever changes. |
| SumUp webhook signing secret | N/A | SumUp does not document a signature or secret for the hosted-checkout webhook (confirmed against developer.sumup.com this sprint — the payload is just `{event_type, id}`). The webhook handler (`/webhooks/sumup`) never trusts the payload for anything beyond "go re-check this id" — see `docs/security/threat-model.md`. Row kept here in case a future SumUp API version adds one. | N/A |
| Flask `SECRET_KEY` | Session signing — only needed once the app sets a session (e.g. admin login, Sprint 6) | Same env-var mechanism, once needed. | Rotate by regenerating and restarting; note this invalidates all existing sessions. |
| Admin credentials | `templates/login.html` exists but is unwired; no auth mechanism chosen yet (Sprint 6 open question, see `docs/project-plan.md`) | TBD — depends on the auth approach chosen. | TBD. |
| GitHub access (push/PR automation) | Git operations against `origin` (`github.com/spycebot/goats-path-woolen-mills.git`) | The existing local credential helper/SSH key already configured on this machine — sufficient for this project's needs so far. A fine-grained PAT should only be requested when something concrete actually needs one beyond that (e.g. a specific `gh api` call), scoped to this repo only, and set as an environment variable or via `gh auth login` — never pasted into a chat/agent conversation, since that persists in logs/history. | Revoke and reissue from GitHub's fine-grained token settings if ever exposed. |

## Principles

- Nothing above is stored in this repo, in `static/`, or in rendered templates.
- Env files live outside the git working tree or are explicitly gitignored (`.gitignore` already excludes `venv/`, `__pycache__/`; add any future `.env`-style file name to it when one is introduced).
- Prefer the narrowest scope available (fine-grained over classic PATs; a dedicated SumUp API key over a master account credential, if SumUp offers that distinction).
- Update this file's inventory the same sprint a new secret is introduced — don't let it drift.
