# Design Decisions — GoatsPathWoollenMills.com

Tracks decisions made in interactive sessions that aren't already settled by `CLAUDE.md` or the design reference material. Append new rows; don't rewrite history — if a decision is later reversed, add a new row noting the reversal and link back with its date.

| Date | Decision | Rationale | Source |
|---|---|---|---|
| 2026-12-05 | Adopt the 8-sprint roadmap in `CLAUDE.md` as written, with no reordering or rescoping, before starting Sprint 0 work. | `CLAUDE.md` names "evaluating, confirming and agreeing on the sprint roadmap" as the first order of business; user confirmed it as-is. | User, this session |
| 2026-12-05 | Sprint 0 this pass covers documentation and audit only (`docs/`, `tests/` scaffold) — no application code changes to `app.py`/`templates/`. | User chose "Confirm roadmap, then do Sprint 0 only" over also starting code changes in the same pass. | User, this session |
| 2026-12-05 | Do not request or paste a GitHub personal access token into this conversation; none was needed for Sprint 0 work since `origin` push/pull already works via the existing local credential setup. | Tokens pasted into a chat transcript persist in conversation history/logs; safer to use `gh auth login` or an env var outside the conversation if a token is ever actually required. | Assistant judgment, this session |
| 2026-12-05 | UFW and service-user gaps found during the Sprint 0 security audit (see `docs/security/server-hardening.md`) are documented but not remediated in this pass. | The VPS (`vps-8733e577`) hosts several other live sites under the same `ubuntu` account; changing firewall scope or re-platforming the service user is a production-infrastructure change needing explicit sign-off, not a doc-only Sprint 0 task. | Assistant judgment, this session |
| 2026-12-05 | Treat `Playfair Display`/`Faustina`/the `mill-*` Tailwind palette in `templates/base.html` as the canonical brand tokens for new checkout pages, rather than the older `Sigmar`/`terzo.css` styling. | `base.html` is what every current live template actually extends; `terzo.css` appears to be a superseded earlier pass (per `docs/design-guidelines.md`). | Assistant judgment from repo inspection, this session |

## Known Open Items (not yet decided)

- Database engine for Sprint 3.
- Admin authentication approach for Sprint 6 (`templates/login.html` exists but is unwired).
- Real source for the "test requirements" link in `CLAUDE.md` (currently a placeholder, `https://test-requirements`).
- SumUp account/API credential provisioning — see `docs/security/secrets.md`.
