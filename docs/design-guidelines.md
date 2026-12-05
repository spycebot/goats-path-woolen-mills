# Design Guidelines — GoatsPathWoollenMills.com

Status date: 2026-12-05
Derived from `docs/reference/` (Figma wireframe export, see `FIGMA.md` for the original prompt/response) and the brand tokens already defined in `templates/base.html`.

## Brand Tokens (current site, `templates/base.html`)

Fonts:
- Display: `Playfair Display` (headings)
- Body: `Faustina` (copy)
- `static/terzo.css` also defines a `Sigmar` display variant from an earlier pass — not currently used in `base.html`'s Tailwind config; treat `Playfair Display` as canonical unless a design decision says otherwise.

Colors (Tailwind `mill` palette):

| Token | Hex | Use |
|---|---|---|
| `mill-green` | `#1a3d0f` | primary dark backgrounds, headings |
| `mill-forest` | `#2d5a1b` | links, secondary accents |
| `mill-sage` | `#4a7c3f` | tertiary accent |
| `mill-cream` | `#f8f4ec` | light backgrounds |
| `mill-amber` | `#b87333` | primary call-to-action buttons |
| `mill-gold` | `#d4a017` | small accents, eyebrow text |

## New Checkout Flow (from `docs/reference/`)

The reference wireframes cover exactly three screens for the SumUp integration — no cart, no account:

1. **Review order** (our page) — order ID, line items, total, "Continue to SumUp" CTA, "Need to change something? Contact us." escape hatch.
2. **Pay on SumUp** (SumUp-hosted, illustrative only in the wireframe) — SumUp collects card details and handles authentication/decline/expiry. We do not reproduce or style this screen; it's out of our control and out of PCI scope for us.
3. **Order status** (our page) — reused for every outcome:
   - **Paid**: "Payment received", itemized receipt, "What happens next" pickup/shipping instructions, "Back to home".
   - **Pending**: "We're checking your payment." → poll/check status.
   - **Failed or expired**: "Payment not completed." → offer retry, but only once the server has independently re-verified the order is unpaid.

Visual language for these screens (as wireframed):
- Rounded-corner card container on a light neutral background, consistent with `mill-cream`.
- Header bar: business name left, "Contact" link right.
- Order summary presented as a shaded panel (line item + unit detail, then total, divider, then grand total in bold).
- Primary action is a solid dark/forest full-width pill button (`mill-forest`/`mill-green` family), matching existing `templates/contact.html` CTA treatment.
- Status chips ("PAID") use a soft tinted pill, text in the dark accent color — same pattern as the existing badge/pill usage in `templates/contact.html`.

## Handoff Rules (binding on implementation, not just visual)

These came from the wireframe's own handoff notes and must be preserved when Sprint 5 implements the real pages:

- **Entry**: a private order link is only ever sent after stock, price, and pickup/shipping are agreed by email — there is no self-service product selection yet (that's `Sprint 4: Product Gallery`, still just browsing, not checkout).
- **On continue**: create or reuse an *active* SumUp checkout for the *server-verified* order total — never trust a client-supplied amount. If SumUp is unavailable, keep the order visible and offer retry rather than failing hard.
- **Confirm on the server**: payment must be verified both on redirect-return *and* via SumUp webhook. Mark an order "Paid" only after that server-side verification — even if the shopper closes the tab and never returns, the webhook path must still be able to mark it paid.
- **Other states share one page**: do not create separate templates/routes per status; branch the single status page on the verified state.

## Content Voice

Existing copy (see `templates/contact.html`, `templates/terms.html`) is plain, direct, and short-sentence — avoid marketing fluff. The wireframe copy ("Check the details you agreed with us before paying.", "Follow the pickup arrangements agreed by email.") matches this tone; keep new copy consistent with it.
