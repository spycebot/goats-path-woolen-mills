# Controls — GoatsPathWoollenMills.com

Status date: 2026-12-05. Each row: the control, where it's implemented, and the test that proves it. Add a row whenever a sprint introduces a new control; don't remove rows for retired controls, mark them superseded instead.

| Control | Implemented where | Proof / test |
|---|---|---|
| SSH key-only auth | VPS `sshd_config`/`sshd_config.d` (`PasswordAuthentication no`, `KbdInteractiveAuthentication no`) | Manual audit, 2026-12-05 (`docs/security/server-hardening.md`). No automated test — infra config, not app code. |
| Unattended security upgrades | VPS `unattended-upgrades` package | `systemctl is-enabled unattended-upgrades` → `enabled`, checked 2026-12-05. |
| No card data touches our server | Architectural: checkout happens entirely on SumUp's hosted page (`docs/design-guidelines.md`) | Enforced by design, not by a runtime check — Sprint 5 implementation must not add any form field that collects card details on our own pages. Revisit this row once Sprint 5 code exists, so it points at an actual test. |
| Server-side payment verification (no trusting client redirect alone) | Design requirement, not yet implemented | To be proven by a Sprint 1/5 test once the checkout verification code exists (e.g. a test asserting the status route doesn't flip to "paid" from a forged redirect without a matching verified webhook/API check). |
| Dependency pinning | `requirements.txt` (all current deps pinned to exact versions) | `pip list --format=freeze` vs `requirements.txt` diff — not yet automated; add to CI once CI exists. |
| Basic route smoke coverage | `tests/test_smoke.py` (Sprint 0) | `pytest` — see `tests/README.md`. |
| CI-enforced test suite | `.github/workflows/tests.yml` (Sprint 1) — runs `pytest` on every push/PR to `main` | GitHub Actions run status on this repo. |
| Environment-based config, no hardcoded debug mode | `config.py` + `app.py`'s `create_app()` (Sprint 1) — `DEBUG`/`SECRET_KEY` come from `FLASK_ENV`/env vars, defaulting to the safe `ProductionConfig` (`DEBUG=False`) when unset | `tests/test_config.py`. Production has no `SECRET_KEY` set yet (see `docs/security/secrets.md`); this is safe today only because nothing in the app uses sessions/flashing yet — must be set before Sprint 6 admin auth lands. |
| Static files served without server-side templating of user input | `templates/` — no route currently accepts user input that's rendered back | Manual review, 2026-12-05; revisit once any form (contact, admin, checkout) is added. |
| Homepage and Product Gallery never 500 if the database is unreachable or not yet provisioned | `app.py`'s shared `load_products()` helper (used by both `home()` and `gallery()`) catches any DB query failure and serves `fallback_products.py`'s static list instead (Sprint 3, extended to `/gallery` in Sprint 4); `config.py`'s `ProductionConfig` also defaults `SQLALCHEMY_DATABASE_URI` to an inert in-memory SQLite DB rather than `None`, since Flask-SQLAlchemy raises at `init_app()` time (not lazily) if no URI is set at all | `tests/test_products.py` and `tests/test_gallery.py` (covers DB-empty fallback, DB-present override, and a forced query exception for each route); manually verified by importing the app with zero env vars set, matching today's actual production environment. |
| Least-privilege DB role | `scripts/provision_postgres.sh` creates a role scoped to its own `goatspathwoollenmills` database only, not a Postgres superuser, on the shared Postgres 17 cluster | Manual review of the script; re-check after it's actually run (not yet run as of this sprint — see `docs/security/secrets.md`). |

## Controls Explicitly Not Yet in Place

Tracked here so they aren't silently forgotten, not because they're acceptable long-term gaps:

- UFW scoped to Cloudflare ranges (see `docs/security/server-hardening.md`).
- Dedicated service user for this app (see `docs/security/server-hardening.md`).
- Actual Postgres provisioning (`scripts/provision_postgres.sh` written but not yet run — needs root; see `docs/security/secrets.md`).
- Webhook signature verification (no webhook endpoint exists yet — Sprint 5).
- Admin authentication (no admin route exists yet — Sprint 6; `templates/login.html` is unwired).
- A real `SECRET_KEY` in production (no value set yet; `config.py` only wires up where it will come from — Sprint 6 must not ship session/auth code before this is set).
