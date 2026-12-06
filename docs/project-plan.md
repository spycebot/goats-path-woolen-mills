# Project Plan — GoatsPathWoollenMills.com E-commerce Integration

Status date: 2026-12-05
Source of truth for scope: `CLAUDE.md` (repo root). This document expands that summary for day-to-day development reference. If the two ever disagree, `CLAUDE.md` wins and this file should be corrected.

## Summary

Goats Path Woollen Mills currently sells packaged wool and woollen garments via an email enquiry process (see `templates/contact.html`) and a third-party listings site (Adverts.ie). This project adds direct, card-present-quality online payment on `https://goatspathwoollenmills.com` itself, using SumUp's hosted checkout, so the business has its own transaction record instead of relying solely on a broker's listing page.

## Problem Statement

1. Many payment brokers are either fraudulent or under-secured; the business wants a provider with a trusted public API and hosted checkout (SumUp), so card data never touches our own server.
2. Friction at the moment of payment causes abandoned sessions — the proposed flow (reviewed order → SumUp-hosted pay → status) is deliberately short and account-free.
3. Transactions need a "paper trail" sufficient for legal, accounting, and provenance purposes — order IDs, verified payment status, and timestamps must be recorded server-side, not inferred from the client.

## Proposed Solution

Integrate the existing Flask site with the SumUp Checkout API:
- No cart, no customer accounts. An order starts as an existing enquiry (email); once stock, price, and pickup/shipping are agreed, the customer is sent a private order link.
- That link shows a **Review order** page (our page), hands off to **SumUp's hosted checkout** (their page, illustrative/no PCI scope for us), and returns to an **Order status** page (our page) that is only ever marked "Paid" after our server verifies the payment with SumUp — via the redirect return *and* a webhook — never from the client alone.
- Pending/failed/expired states reuse the single status page rather than adding more screens.

Reference wireframes: `docs/reference/FIGMA.md` and the accompanying `customer-screen*.svg` / `handoff-notes*.svg` / `step-label*.svg` exports. See `docs/design-guidelines.md` for the extracted content and visual rules.

## Sprint Roadmap

Agreed as written in `CLAUDE.md` on 2026-12-05 (see `docs/design-decisions.md` for the confirmation record). Each sprint ends with an update to `docs/security/` per the Security Profile requirement in `CLAUDE.md`.

| # | Sprint | Status | Notes |
|---|--------|--------|-------|
| 0 | Security Baseline and Documentation | Done | Roadmap confirmed, `docs/` scaffold created, initial security baseline audited against the live VPS, `tests/` scaffold added. |
| 1 | Platform Groundwork and Initial Test Suite | Done | `app.py` moved to an app-factory pattern (`create_app()`), with `config.py` adding environment-based config (`development`/`testing`/`production`, selected via `FLASK_ENV`). `tests/` expanded with `conftest.py` fixtures and `test_config.py`; CI added (`.github/workflows/tests.yml`) running `pytest` on every push/PR to `main`. |
| 2 | Review and evaluation of present public-facing UI | Done | Full findings in `docs/ui-audit.md`. Removed 11 confirmed-dead/orphaned static files (unreferenced CSS/JS, leftover thumbnail images, two unrelated accidental uploads) and fixed a stale hardcoded copyright year. Several findings (Adverts.ie-only CTAs, the broken/unwired `login.html`, missing meta descriptions, the Tailwind CDN script dependency, unlabeled decorative SVGs) were documented but intentionally left for the sprints that actually own them. |
| 3 | Database and wiring to front-end | App-side done; infra provisioning pending | PostgreSQL chosen (user confirmed — this VPS already runs Postgres 17 for informationarbitrage.org). Added `models.py` (`Product`), Flask-Migrate migrations (`migrations/`), a seed script (`scripts/seed_db.py`), and wired the homepage's "Featured Yarns" section to query the DB — with a tested fallback to `fallback_products.py`'s static list if the DB is unreachable or not yet provisioned, so this ships safely ahead of the actual Postgres rollout. `scripts/provision_postgres.sh` is written but has *not* been run — it needs root, which this session doesn't have; see `docs/security/secrets.md` for the handoff. |
| 4 | Product Gallery | Done | Added a `/gallery` route and `templates/gallery.html` listing every product (not just the homepage's featured subset), with client-side category filtering (Alpine, matching the pattern already used for the mobile nav) and a per-product "Enquire About This" mailto CTA pre-filled with the product name — reusing the existing no-backend email-enquiry flow from `templates/contact.html`, since real checkout doesn't exist until Sprint 5. Extracted the product card markup into `templates/_macros.html` so `index.html` and `gallery.html` share one implementation. Refactored `app.py`'s DB-fallback logic into a shared `load_products()` helper used by both routes. Replaced every "Shop Now"/"Browse Listings"/"View All Listings"/"Browse Current Stock" CTA (nav, homepage hero, homepage CTA banner, about page, 404 page) with links to `/gallery`, resolving the CTA finding `docs/ui-audit.md` flagged as belonging to this sprint. Left narrative mentions of Adverts.ie (about page's "how we work" text, contact page, footer's "Current Listings on Adverts.ie" link) untouched — those describe where current stock is actually listed today and are factual/legal content, not navigation, so rewriting them belongs to Sprints 7/8. |
| 5 | Purchase transaction pages (Order confirmation, Payment execution, Transaction confirmation) | App-side done; SumUp credentials pending | Implements the 3-screen flow in `docs/reference/`: `/order/<token>` (Review, `templates/order_review.html`), `/order/<token>/pay` (Payment execution — creates a SumUp hosted checkout and redirects there), and `/order/<token>/status` (Transaction confirmation, reused for pending/failed/expired per the design note, `templates/order_status.html`). Added an `Order` model + migration, a `sumup_client.py` wrapper around the SumUp Checkouts API, and `scripts/create_order.py` (a CLI stand-in for turning an agreed email enquiry into a private order link, until Sprint 6's Admin Page provides a UI for the same action). Payment status is never trusted from the redirect or the webhook body — both only trigger a server-to-server `GET /v0.1/checkouts/{id}` re-check, which is the only thing that ever sets `Order.status` (see `docs/security/threat-model.md`). `SUMUP_API_KEY`/`SUMUP_MERCHANT_CODE` are not yet provisioned — that requires an actual SumUp merchant account, which only the business owner can create; until then, `pay_order()` shows a plain "temporarily unavailable" message rather than attempting a call. See `docs/security/secrets.md` for the handoff. |
| 6 | Admin Page (site-wide overview and controls) | Not started | Needs an authentication decision — see Open Questions. |
| 7 | Additional content pages | Not started | |
| 8 | Finalisation of legal pages (Terms, Privacy, Contact, Governing Law) | Not started | Current `templates/terms.html` still references third-party-platform-only sales; must be rewritten once direct checkout ships. |

## Open Questions / Gaps Carried Forward

- **Test requirements source**: `CLAUDE.md` links test requirements to `https://test-requirements`, which is not a resolvable URL. Needs a real link or an inline spec before Sprint 1 can treat it as authoritative.
- **Postgres provisioning**: `scripts/provision_postgres.sh` needs to actually be run (as root) before Sprint 3 is fully complete — see `docs/security/secrets.md`. Until then, production keeps serving the static fallback product list, which is safe but not the point of the sprint.
- **Admin authentication**: not yet chosen (Sprint 6 blocker). `templates/login.html` exists but is not wired to any route in `app.py`.
- **SumUp account/API credentials**: `SUMUP_API_KEY`/`SUMUP_MERCHANT_CODE` are not yet provisioned — this requires the business owner to create (or already have) a SumUp merchant account and generate an API key from its dashboard; this assistant session has no way to do that on anyone's behalf. See `docs/security/secrets.md` for where the values must live once issued, and how `pay_order()` degrades safely without them in the meantime.
- **Order creation UI**: `scripts/create_order.py` (Sprint 5) is a CLI stand-in for creating a private order link from an agreed email enquiry. Sprint 6's Admin Page is where this should get a real UI, once the admin-authentication question above is settled.
- **UFW/service-user hardening gaps** found during the Sprint 0 security audit are tracked in `docs/security/server-hardening.md` rather than fixed in this pass, since they're production-infrastructure changes on a VPS shared with other live sites and need explicit sign-off.
