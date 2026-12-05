# Threat Model — GoatsPathWoollenMills.com

Status date: 2026-12-05. Review this file's line items during every sprint (per `CLAUDE.md`) and update the "Last reviewed" sprint column.

## Assets

| Asset | Where it lives today | Where it will live (post-SumUp) |
|---|---|---|
| Customer PII (name, email, pickup/shipping address) | Inbound email only (`photius@shannonware.com`) | Order records, once Sprint 3 adds a database |
| Payment card data | Never touches us — buyers currently pay off-platform (Adverts.ie / arranged directly) | Still never touches us — SumUp's hosted checkout collects it; we only ever see a checkout ID and a verified status |
| SumUp API credentials (secret key / webhook signing secret) | Not yet provisioned | Server-side only — see `docs/security/secrets.md` |
| Order/transaction records (the "paper trail" `CLAUDE.md` calls for) | None yet | Database (Sprint 3) + server logs |
| Site source and server config | This git repo + the VPS (`vps-8733e577`) | Same |
| Admin interface | `templates/login.html` exists, unwired, no backing route | Sprint 6 |

## Trust Boundaries

1. Browser ↔ Flask app (public internet, in front of Cloudflare per `CLAUDE.md`'s hardening baseline).
2. Flask app ↔ SumUp API (outbound, authenticated with our secret key).
3. SumUp ↔ Flask app webhook endpoint (inbound, must be authenticated via signature — this is also a trust boundary attackers will target to forge "paid" status).
4. Flask app ↔ database (once Sprint 3 lands).
5. Operator/admin ↔ admin interface (once Sprint 6 lands).
6. This repo ↔ GitHub (`origin`) — anyone with push access or a leaked token can alter what's deployed.

## Attacker Goals and Mitigations

| Attacker goal | Mitigation | Status |
|---|---|---|
| Forge a "Paid" status without paying (e.g. replay/guess the return URL, or hit the status route directly) | Never trust the client-side redirect alone; verify payment server-to-server with SumUp on return *and* via webhook before marking an order paid (per `docs/design-guidelines.md` handoff rules) | Designed, not yet implemented (Sprint 5) |
| Forge or replay a SumUp webhook | Verify webhook signatures; treat the webhook as the authoritative path (so it works even if the shopper never returns) | Designed, not yet implemented (Sprint 5) |
| Steal SumUp API/webhook secrets | Keep secrets out of the repo and out of templates/static; env-var or secret-file injection only; see `docs/security/secrets.md` | Not yet applicable — no secrets provisioned yet |
| Steal customer PII | Minimize what's stored; restrict DB/file access to the service account; HTTPS end-to-end | Partially applicable — no DB yet, no PII stored server-side yet |
| Tamper with order totals client-side | Server computes/verifies the total from agreed order data, never from a client-supplied amount | Designed, not yet implemented (Sprint 5) |
| Deface the site / RCE via a dependency vuln | Pinned dependencies (`requirements.txt`), unattended security upgrades on the VPS, minimal attack surface (no file upload, no raw SQL yet) | Partially met — see `docs/security/server-hardening.md` for the actual audited state |
| Abuse the public `/contact` mailto link or any future form | Currently a `mailto:` link, not a server-side form — no injection surface yet. Revisit if a real contact form is added. | Met (no form exists) |
| Gain unauthorized admin access once Sprint 6 ships | Authentication + authorization design TBD; must not ship `templates/login.html` without a real backing auth mechanism | Open question, tracked in `docs/project-plan.md` |
| Compromise the shared VPS to pivot into this app | VPS hosts several other live sites under the same `ubuntu` account; a compromise of any one app's deploy credentials is a risk to the others too | Open gap — see `docs/security/server-hardening.md` |
| Push malicious code via a compromised GitHub credential | Use fine-grained PATs scoped to this repo only when a token is actually needed, never a broad/classic token; never paste tokens into chat/logs | Process guidance only — no enforcement mechanism yet |

## Explicitly Out of Scope (for now)

- PCI DSS compliance beyond SAQ-A-eligible patterns — we rely on SumUp's hosted checkout specifically so full card data never reaches our server or logs.
- Any cart/account system — the product flow (per `docs/reference/FIGMA.md`) is enquiry-first with a private order link, not self-service checkout, until Sprint 4+ changes that.
