# Controls — GoatsPathWoollenMills.com

Status date: 2026-12-05. Each row: the control, where it's implemented, and the test that proves it. Add a row whenever a sprint introduces a new control; don't remove rows for retired controls, mark them superseded instead.

| Control | Implemented where | Proof / test |
|---|---|---|
| SSH key-only auth | VPS `sshd_config`/`sshd_config.d` (`PasswordAuthentication no`, `KbdInteractiveAuthentication no`) | Manual audit, 2026-12-05 (`docs/security/server-hardening.md`). No automated test — infra config, not app code. |
| Unattended security upgrades | VPS `unattended-upgrades` package | `systemctl is-enabled unattended-upgrades` → `enabled`, checked 2026-12-05. |
| No card data touches our server | Architectural: checkout happens entirely on SumUp's hosted page (`docs/design-guidelines.md`) | Enforced by design, not by a runtime check — Sprint 5 implementation must not add any form field that collects card details on our own pages. Revisit this row once Sprint 5 code exists, so it points at an actual test. |
| Server-side payment verification (no trusting client redirect alone) | Design requirement, not yet implemented | To be proven by a Sprint 1/5 test once the checkout verification code exists (e.g. a test asserting the status route doesn't flip to "paid" from a forged redirect without a matching verified webhook/API check). |
| Dependency pinning | `requirements.txt` (all current deps pinned to exact versions) | `pip list --format=freeze` vs `requirements.txt` diff — not yet automated; add to CI once CI exists. |
| Basic route smoke coverage | `tests/test_smoke.py` (added this sprint) | `pytest` — see `tests/README.md`. |
| Static files served without server-side templating of user input | `templates/` — no route currently accepts user input that's rendered back | Manual review, 2026-12-05; revisit once any form (contact, admin, checkout) is added. |

## Controls Explicitly Not Yet in Place

Tracked here so they aren't silently forgotten, not because they're acceptable long-term gaps:

- UFW scoped to Cloudflare ranges (see `docs/security/server-hardening.md`).
- Dedicated service user for this app (see `docs/security/server-hardening.md`).
- Webhook signature verification (no webhook endpoint exists yet — Sprint 5).
- Admin authentication (no admin route exists yet — Sprint 6; `templates/login.html` is unwired).
- CI-enforced test suite (no CI configured yet — candidate for Sprint 1).
