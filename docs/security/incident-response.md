# Incident Response — GoatsPathWoollenMills.com

Status date: 2026-12-05.

## Reporting a Vulnerability

Email **photius@shannonware.com** (site contact, per `templates/contact.html`) with a description of the issue and, if possible, steps to reproduce. Please don't publicly disclose a vulnerability before it's been addressed. There is no bug bounty.

> Open item: this project has no dedicated `security@` alias or PGP key yet. Add one here once/if the operator sets one up; until then the general contact address is the only reporting path.

## Leaked Key (SumUp API key, Postgres credential, or any future secret)

1. Rotate the credential immediately at the source (the SumUp dashboard for the API key; `scripts/provision_postgres.sh` re-run for the DB password — see `docs/security/secrets.md`), invalidating the old one.
2. Update the running app's environment with the new value and restart `goatspathwoollenmills.service` (`sudo systemctl restart goatspathwoollenmills`).
3. Check SumUp's dashboard/API logs (once available) for any transactions made with the leaked key during the exposure window.
4. If the leak was via a commit to this repo, do not rely on history rewrite alone — treat the credential as permanently compromised and rotate it; a force-push does not retroactively protect anything already cached/forked/cloned.
5. Record what happened and the fix in this file's change log at the bottom.

## Abuse of the Site

Examples: spam through a future contact form, checkout/webhook abuse (forged "paid" attempts — see `docs/security/threat-model.md`), scraping.

1. Identify the pattern (source IPs, request path, timing) from nginx/gunicorn logs.
2. If it's a single abusive source, block at Cloudflare (preferred, since Cloudflare already fronts the site) rather than only at the VPS firewall.
3. If it's webhook/payment forgery, treat it as a security incident, not just abuse: verify no order was incorrectly marked paid. This should be structurally hard — `app.py`'s webhook and status routes only ever set `Order.status` from a fresh server-to-server `GET /v0.1/checkouts/{id}` call, never from the webhook body or a redirect alone (see `docs/security/threat-model.md`) — but still cross-check SumUp's own transaction log against our `orders` table to be sure.
4. For sustained/automated abuse, consider Cloudflare rate limiting or a WAF rule rather than ad hoc UFW edits (see the UFW gap noted in `docs/security/server-hardening.md`).

## Outage

1. Check the relevant systemd unit first: `sudo systemctl status goatspathwoollenmills` (the app runs under this unit + `goatspathwoollenmills.socket`, see `/etc/systemd/system/goatspathwoollenmills.service`).
2. Check gunicorn/application logs via `journalctl -u goatspathwoollenmills`.
3. Confirm the Unix socket exists and is being served (`/run/goatspathwoollenmills.sock`) and that the front-end web server (nginx) config for this vhost points at it.
4. Because this VPS hosts multiple other sites under the same account, confirm whether the outage is isolated to this app or system-wide (check the other `*.service` units) before assuming a cause.
5. **"September 502 lessons"**: `CLAUDE.md` references lessons from a September 502 outage, but no details of that incident are captured anywhere in this repo or its history. This needs the operator to supply what actually happened and what was learned, so it can be written up here as a concrete runbook step (e.g. "check X before restarting Y") rather than left as a placeholder.

## Change Log

| Date | Incident | Summary | Resolution |
|---|---|---|---|
| — | — | No incidents logged yet. | — |
