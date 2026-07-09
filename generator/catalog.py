"""Catalog builder for Analog Heroes: hero journal line + accessory long tail."""
import random

from generator.fees import classify_size_tier

COVER_THEMES = [
    "florals", "mandala", "celestial", "nautical", "woodland",
    "americana", "pixel_art", "retro_arcade", "watercolor", "minimalist",
    "botanical", "geometric", "vintage_maps", "ocean_waves", "mountain_sunrise",
    "cottagecore", "gothic", "rainbow_gradient", "coffee_lover", "cat_doodles",
]
RULINGS = ["dotted", "lined", "graph", "blank"]
SIZES = ["a5", "a4"]
PAGES = [120, 192, 240]

# journals: price by size and page count, weight grows with both
_JOURNAL_BASE_PRICE = {"a5": 14.0, "a4": 17.5}
_PAGE_PRICE_BUMP = {120: 0.0, 192: 1.5, 240: 3.0}
_JOURNAL_WEIGHT = {("a5", 120): 220, ("a5", 192): 300, ("a5", 240): 360,
                   ("a4", 120): 420, ("a4", 192): 560, ("a4", 240): 660}
_JOURNAL_DIMS = {"a5": (21.0, 14.8, 1.8), "a4": (29.7, 21.0, 2.2)}


def _ship_cost(rng, weight_g):
    """Seller's average FBM outbound cost: base + weight, small noise."""
    return round(3.60 + weight_g * 0.004 + rng.uniform(-0.25, 0.25), 2)


def _row(rng, sku, name, category, price, weight_g, dims):
    l_cm, w_cm, h_cm = dims
    return {
        "sku": sku,
        "product_name": name,
        "category": category,
        "price": round(price, 2),
        "unit_cost": round(price * rng.uniform(0.25, 0.40), 2),
        "weight_g": weight_g,
        "dim_l_cm": l_cm,
        "dim_w_cm": w_cm,
        "dim_h_cm": h_cm,
        "ship_cost_avg": _ship_cost(rng, weight_g),
        "size_tier": classify_size_tier(weight_g, l_cm, w_cm, h_cm),
        "lifecycle": "active",
        "discontinue_date": "",
    }


def build_journals(rng):
    """Enumerate the journal matrix, then drop ~60 combos so the catalog
    is realistically sparse (not every theme in every format)."""
    combos = [(t, r, s, p) for t in COVER_THEMES for r in RULINGS
              for s in SIZES for p in PAGES]
    dropped = set(rng.sample(range(len(combos)), 60))
    rows = []
    for i, (theme, ruling, size, pages) in enumerate(combos):
        if i in dropped:
            continue
        sku = f"ah_jrn_{theme}_{ruling}_{size}_{pages}"
        name = (f"{theme.replace('_', ' ').title()} {ruling.title()} Journal "
                f"{size.upper()} {pages} Pages")
        price = (_JOURNAL_BASE_PRICE[size] + _PAGE_PRICE_BUMP[pages]
                 + rng.choice([0.0, 0.49, 0.99]))
        rows.append(_row(rng, sku, name, category="journals", price=price,
                         weight_g=_JOURNAL_WEIGHT[(size, pages)], dims=_JOURNAL_DIMS[size]))
    return rows
