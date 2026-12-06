# Threat Model — GoatsPathWoollenMills.com

Status date: 2026-12-05. Review this file's line items during every sprint (per `CLAUDE.md`) and update the "Last reviewed" sprint column.

## Assets

| Asset | Where it lives today | Where it will live (post-SumUp) |
|---|---|---|
| Customer PII (name, email, pickup/shipping address) | Inbound email only (`photius@shannonware.com`) | Order records, once Sprint 3 adds a database |
| Payment card data | Never touches us — buyers currently pay off-platform (Adverts.ie / arranged directly) | Still never touches us — SumUp's hosted checkout collects it; we only ever see a checkout ID and a verified status |
| SumUp API credentials (secret key) | Not yet provisioned | Server-side only — see `docs/security/secrets.md`. (SumUp does not document a webhook signing secret for hosted checkouts — see the webhook mitigation row below for how this is handled instead.) |
| Order/transaction records (the "paper trail" `CLAUDE.md` calls for) | None yet | Database (Sprint 3) + server logs |
| Site source and server config | This git repo + the VPS (`vps-8733e577`) | Same |
| Admin interface | `templates/login.html` exists, unwired, no backing route | Sprint 6 |

## Trust Boundaries

1. Browser ↔ Flask app (public internet, in front of Cloudflare per `CLAUDE.md`'s hardening baseline).
2. Flask app ↔ SumUp API (outbound, authenticated with our secret key).
3. SumUp ↔ Flask app webhook endpoint (inbound; SumUp's hosted-checkout webhook carries no signature or status — see below for why that's survivable).
4. Flask app ↔ database (once Sprint 3 lands).
5. Operator/admin ↔ admin interface (once Sprint 6 lands).
6. This repo ↔ GitHub (`origin`) — anyone with push access or a leaked token can alter what's deployed.

## Attacker Goals and Mitigations

| Attacker goal | Mitigation | Status |
|---|---|---|
| Forge a "Paid" status without paying (e.g. replay/guess the return URL, or hit the status route directly) | `/order/<token>/status`, the SumUp `redirect_url` target, never trusts that it was reached via a real payment — every visit re-fetches the checkout from SumUp's API (`GET /v0.1/checkouts/{id}`) and only ever sets `Order.status` from that authoritative response | Implemented (Sprint 5), `tests/test_orders.py::test_order_status_page_never_trusts_a_redirect_without_reverifying` |
| Forge or replay a SumUp webhook to fake a paid status | SumUp's documented hosted-checkout webhook payload for `CHECKOUT_STATUS_CHANGED` carries only `{event_type, id}` — no status field exists to forge, and no signature header is documented for this API version (confirmed against developer.sumup.com during this sprint). The webhook handler never sets `Order.status` from the request body; it only uses the `id` to trigger the same authoritative `GET /v0.1/checkouts/{id}` re-check used above. Worst case for a forged/replayed call: it re-confirms a real checkout's real status (harmless), or looks up a nonexistent/guessed id and no-ops (logged). | Implemented (Sprint 5), `tests/test_orders.py::test_webhook_never_trusts_its_own_payload_for_status` |
| Forge the `/order/<token>/pay` POST via CSRF | Not applicable: there's no session/cookie-based authority to ride — the unguessable `token` itself (24 bytes, `secrets.token_urlsafe`) is the only access control, and forging the request already requires knowing it, at which point the attacker has the same access the real link grants anyway | Reviewed, accepted (Sprint 5) — revisit if orders ever gain session-based auth |
| Enumerate or guess another customer's order token | Tokens are generated with `secrets.token_urlsafe(24)`, not sequential ids; unknown tokens 404 with no distinguishing information | Implemented (Sprint 5) |
| Steal the SumUp API key | Keep it out of the repo and out of templates/static; env-var/secret-file injection only, same `EnvironmentFile=` mechanism as the Postgres credential; see `docs/security/secrets.md` | Mechanism ready, not yet provisioned — see `docs/security/secrets.md` |
| Steal customer PII (order records now store name/email) | Restrict DB access to the least-privilege Postgres role (Sprint 3); HTTPS end-to-end; order pages are `noindex`/unguessable | Partially met — DB role exists, but Postgres itself isn't provisioned yet (`docs/project-plan.md`) |
| Tamper with order totals client-side | `Order.amount` is set once, server-side, when staff create the order (`scripts/create_order.py`); the pay/status/webhook routes never accept or trust a client-supplied amount | Implemented (Sprint 5) |
| Deface the site / RCE via a dependency vuln | Pinned dependencies (`requirements.txt`), unattended security upgrades on the VPS, minimal attack surface (no file upload, no raw SQL yet) | Partially met — see `docs/security/server-hardening.md` for the actual audited state |
| Abuse the public `/contact` mailto link or any future form | Currently a `mailto:` link, not a server-side form — no injection surface yet. Revisit if a real contact form is added. | Met (no form exists) |
| Gain unauthorized admin access once Sprint 6 ships | Authentication + authorization design TBD; must not ship `templates/login.html` without a real backing auth mechanism | Open question, tracked in `docs/project-plan.md` |
| Compromise the shared VPS to pivot into this app | VPS hosts several other live sites under the same `ubuntu` account; a compromise of any one app's deploy credentials is a risk to the others too | Open gap — see `docs/security/server-hardening.md` |
| Push malicious code via a compromised GitHub credential | Use fine-grained PATs scoped to this repo only when a token is actually needed, never a broad/classic token; never paste tokens into chat/logs | Process guidance only — no enforcement mechanism yet |

## Explicitly Out of Scope (for now)

- PCI DSS compliance beyond SAQ-A-eligible patterns — we rely on SumUp's hosted checkout specifically so full card data never reaches our server or logs.
- Any cart/account system — the product flow (per `docs/reference/FIGMA.md`) is enquiry-first with a private order link, not self-service checkout, until Sprint 4+ changes that.
