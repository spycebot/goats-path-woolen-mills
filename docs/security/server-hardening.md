# Server Hardening — GoatsPathWoollenMills.com

Status date: 2026-12-05. Audited directly on the live VPS (`vps-8733e577`) during this session using read-only commands — no configuration was changed. The VPS hosts several other live sites (dopaminemenu.net, jammmusic.com, terzotechnical.com, informationarbitrage.org, terzotech.net dev/beta) under the same host, so any change here affects shared infrastructure and needs explicit sign-off before it's made.

Baseline required by `CLAUDE.md`:

| Control | Required | Audited state (2026-12-05) | Status |
|---|---|---|---|
| SSH keys only | Password auth disabled | `PasswordAuthentication no` (`/etc/ssh/sshd_config.d/60-cloudimg-settings.conf`); `KbdInteractiveAuthentication no` (`/etc/ssh/sshd_config`) | **Met** |
| UFW scoped to Cloudflare ranges | Only Cloudflare's published IP ranges allowed to reach 80/443; 22 restricted as appropriate | `ufw status verbose` shows 22/80/443 (v4 and v6) all `ALLOW IN` from **Anywhere** — not scoped to Cloudflare | **Gap** — open item, not fixed in this pass (see below) |
| Unattended upgrades | Enabled | `unattended-upgrades` package installed and `systemctl is-enabled` reports `enabled` | **Met** |
| Service users | Each site runs as its own dedicated, least-privileged service account | `goatspathwoollenmills.service` runs as `User=ubuntu Group=www-data` — the same shared `ubuntu` account most other sites on the box also run as (two others, `jammmusic` and `informationarbitrage`, do have dedicated service users) | **Gap** |
| Audit file permissions | No world-writable secrets, correct ownership | App directory is `ubuntu:www-data`/`ubuntu:ubuntu`, mode 755/775, no secrets files present yet (no `.env`, `*secret*`, `*.key`, `*credentials*` found under the app root). The app's gunicorn socket `/run/goatspathwoollenmills.sock` is `srw-rw-rw-` (0666, root:root) — wider than strictly necessary for a socket only nginx needs to reach, though consistent with the other sites' sockets on this box. | **Partially met** — nothing sensitive exposed yet, but re-check once SumUp secrets are introduced (Sprint 5) |

## Gaps Carried Forward (not remediated this pass)

1. **UFW not scoped to Cloudflare ranges.** Tightening this to Cloudflare's IP list is a real security improvement, but a firewall change on a box serving multiple other live sites risks locking out legitimate traffic (e.g. direct health checks, or any site not actually proxied through Cloudflare) if done without first confirming every site on the box is Cloudflare-fronted. Needs an explicit decision + maintenance-window-style change, not a silent edit.
2. **Shared `ubuntu` service user.** Re-platforming `goatspathwoollenmills.service` to a dedicated service account (as `jammmusic`/`informationarbitrage` already use) reduces blast radius if this app is ever compromised, but changing the systemd unit's `User=`/`Group=` and the on-disk ownership touching the socket/venv/working directory is an operational change best scheduled deliberately, with a restart verified, rather than done opportunistically during a docs pass.

Both are tracked as backlog items against Sprint 0/1 in `docs/project-plan.md`; action them only with explicit user go-ahead.

## Additional Observation (not in the `CLAUDE.md` baseline list)

- `fail2ban` is not installed. Not required by the stated baseline, but worth considering once the app exposes any authenticated endpoint (admin login, Sprint 6) or a webhook receiver (Sprint 5) that could be brute-forced or hammered.
