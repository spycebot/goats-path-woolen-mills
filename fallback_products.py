"""Static stand-in for the featured-products DB query.

Used only if the database is unreachable or not yet provisioned, so the
homepage never 500s during the Postgres rollout (see docs/project-plan.md,
Sprint 3). Mirrors exactly the three products seeded into the database by
scripts/seed_db.py, so the page renders identically either way.
"""

from types import SimpleNamespace

FEATURED_PRODUCTS = [
    SimpleNamespace(
        slug="knoll-knitting-wool",
        name="KNOLL Brand Knitting Wool",
        category="Knitting Machine & Hand Knitting",
        badge_class="bg-green-100 text-mill-forest",
        description=(
            "High-quality KNOLL brand wool on cones — superb for knitting machine use, "
            "hand knitting, or loom weaving. Available in navy, beige, baby blue, and "
            "light pink. Luxuriously soft; ideal for baby blankets or sensitive skin."
        ),
        detail="8+ kg lots available · Multiple colours",
        image_filename="IMG_20250202_161322_HDR_KNOLL_brand_Knitting_Wool_1024x771.jpg",
        image_alt="KNOLL brand knitting wool on cones",
        image_container_class="",
        image_class="object-cover",
    ),
    SimpleNamespace(
        slug="dyneema-merino-wool",
        name="Dyneema Merino Wool",
        category="Specialty / Performance Yarn",
        badge_class="bg-stone-100 text-stone-600",
        description=(
            "Rare and hard-to-find Dyneema Merino wool in a striking charcoal grey/black. "
            "The same technical fibre used in military tactical base layers — lightweight, "
            "warm, and remarkably durable. Perfect on a knitting machine or by hand."
        ),
        detail="5-cone lots · Charcoal/black",
        image_filename="IMG_20250202_131517_HDR_Dyneema_Merino_Wool_Cones_771x1024.jpg",
        image_alt="Dyneema Merino wool cones in charcoal",
        image_container_class="",
        image_class="object-cover object-top",
    ),
    SimpleNamespace(
        slug="john-hanly-woollen-mill-cones",
        name="John Hanly Woollen Mill Cones",
        category="Rare & Discontinued",
        badge_class="bg-amber-100 text-amber-700",
        description=(
            "The very cones used to weave those beautiful Irish blankets you see in gift "
            "shops. 11+ kg of pure Irish wool remnants including discontinued and rare "
            "shades — vivid colours that photos simply can't capture. Ideal for loom "
            "weaving, knitting machines, or fine crochet."
        ),
        detail="100% Irish Wool · €20/kg · Job lot discount available",
        image_filename="IMG_20250202_173908_Hero_1024x771.jpg",
        image_alt="John Hanly woollen mill cones",
        image_container_class="bg-mill-cream flex items-center justify-center",
        image_class="object-cover",
    ),
]
