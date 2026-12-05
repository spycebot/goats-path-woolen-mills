# UI Audit — Sprint 2

Status date: 2026-12-05. Review and evaluation of the present public-facing interface (`templates/`, `static/`), reconciled against `docs/design-guidelines.md`. This is a point-in-time audit, not a living document — append a new dated section for future audits rather than rewriting this one.

## Pages Reviewed

`index.html`, `about.html`, `contact.html`, `terms.html`, `privacy.html`, `error_404.html`, `base.html` (shared layout), and the unwired `login.html`.

## Consistency Against `docs/design-guidelines.md`

All live pages extend `base.html` and consistently use the documented brand tokens (`Playfair Display`/`Faustina` fonts, `mill-*` Tailwind color palette) and the plain, direct content voice. No inconsistency found here — the brand system is applied uniformly across every page.

## Findings Acted On This Sprint

| Finding | Action |
|---|---|
| `static/main.css`, `static/support.css`, `static/terzo.css`, `static/terzo.js` are not referenced by any template (confirmed via repo-wide grep) — leftovers from the pre-Tailwind design pass noted in `docs/design-guidelines.md`. | Removed. |
| Five orphaned image thumbnails (`*_40x30.jpg`, `*_40x27.jpg`, `wool-not-found-40x28.png`) — leftovers from a blur-preload feature that git history shows was since removed from `index.html` ("Implement removal of unblur for index page images"), but the thumbnail files themselves were never deleted. | Removed. |
| `static/Rizz-Not-Found_10MAY2024.png` and `static/Stage-Master-WIP-UI_10MAY2024.png` — not referenced anywhere, and not actually Goats Path content: the first is a movie still, the second is a screenshot of an unrelated Terzo Technical desktop tool (and visibly includes a local LAN IP address in the screenshot). Both appear to have been added to this repo's `static/` by accident. | Removed. |
| Footer copyright was hardcoded `&copy; 2025` (stale, a year out of date as of this audit). | Made dynamic: `app.py` now injects `current_year` via a Jinja context processor, `base.html` renders `{{ current_year }}`. Covered by `tests/test_smoke.py::test_footer_copyright_year_is_current`. |

All removed files are still recoverable from git history (`git log --diff-filter=D -- <path>`) if any turn out to be wanted after all.

## Findings Documented, Not Acted On (need a decision or belong to a later sprint)

- **Every "Shop Now" / "Browse Listings" CTA (nav, hero, footer, 404 page, about page) points off-site to Adverts.ie**, and `templates/terms.html` says sales are "conducted through third-party platforms." This is accurate to how the business operates *today*, but it's the thing Sprints 4/5/8 exist to change (Product Gallery, Purchase pages, legal-page finalisation). Already tracked in `docs/project-plan.md`; not touched here since rewriting these is the point of those later sprints, not this review.
- **`templates/login.html` is broken and orphaned**: malformed Jinja (`{% block title %}Login <Page>% endblock %</Page>`), extends a `{% block content %}` that `base.html` doesn't define (only `body`/`head` exist), and has no backing route in `app.py`. It renders nothing reachable today. Left as-is rather than patched, since Sprint 6 ("Admin Page") is where real auth and a real login template should get designed together — patching the syntax now would just produce a different-shaped placeholder for Sprint 6 to redo anyway.
- **No `<meta name="description">` (or Open Graph tags) on any page** — each page sets a good `<title>` via `{% block title %}` but nothing for search-result snippets or link previews. Worth adding, but it's a straightforward per-page content task better scoped with Sprint 7 ("Additional content pages") than slipped into a review sprint.
- **Tailwind is loaded from the `cdn.tailwindcss.com` script tag**, not a build step. This is fine for a small static-content site and keeps things simple, but it does mean the full Tailwind JIT compiler runs client-side on every page load, and the project takes a runtime dependency on a third-party CDN being up. Flagging as an architecture trade-off to revisit explicitly (e.g. in Sprint 1-style "platform groundwork" if ever repeated) rather than changing it unprompted here.
- **Decorative inline SVG icons throughout `index.html`/`about.html`/`contact.html` aren't marked `aria-hidden="true"`**, so screen readers may announce them as unlabeled graphics alongside the adjacent text they're decorating. Low severity, but a real accessibility nit; scoped as a batch fix if/when the UI gets revisited with accessibility specifically in mind, rather than a scattered partial fix here.

## Not Reviewed This Pass

- Cross-browser/device rendering (no browser automation was run this sprint — Tailwind's responsive classes look correct by inspection, but this isn't a substitute for actually opening the pages).
- Lighthouse/performance scoring, image compression/format (the hero/product JPEGs are reasonably sized but weren't re-optimized).
- `ads.txt` / AdSense configuration correctness (outside the scope of "public-facing UI").
