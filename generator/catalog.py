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


DATED_CATEGORIES = {"inserts"}

# category -> (price_range, weight_range_g, dims_cm, item name slugs)
_LONG_TAIL = {
    "inserts": ((8.0, 14.0), (60, 140), (21.0, 14.8, 0.8), [
        "dated_calendar_2024_a5", "dated_calendar_2024_a4",
        "dated_calendar_2025_a5", "dated_calendar_2025_a4",
        "habit_tracker_a5", "habit_tracker_a4", "meal_planner_a5",
        "meal_planner_a4", "budget_sheets_a5", "budget_sheets_a4",
        "weekly_layout_a5", "weekly_layout_a4", "gratitude_log_a5",
        "gratitude_log_a4",
    ]),
    "folders_binders": ((12.0, 24.0), (250, 550), (32.0, 24.0, 3.5), [
        "ring_binder_classic_a5", "ring_binder_classic_a4",
        "ring_binder_slim_a5", "ring_binder_slim_a4",
        "discbound_cover_a5", "discbound_cover_a4",
        "folio_snap_a5", "folio_snap_a4",
    ]),
    "stencils": ((8.0, 12.0), (30, 60), (18.0, 10.0, 0.2), [
        f"stencil_{d}" for d in [
            "alphabet_serif", "alphabet_script", "numbers", "banners",
            "dividers", "icons_daily", "icons_travel", "icons_fitness",
            "arrows", "borders", "circles", "mandala_mini", "florals_mini",
            "weather", "moods", "calendar_grid", "habit_grid", "stars",
            "leaves", "geometric_mix", "waves", "mountains", "celestial_mini",
            "speech_bubbles",
        ]
    ]),
    "stamps_ink": ((9.0, 16.0), (80, 200), (12.0, 8.0, 3.0), [
        "stamp_date_rotary", "stamp_days_of_week", "stamp_checkbox",
        "stamp_arrow_set", "stamp_banner_set", "stamp_habit_icons",
        "stamp_weather_icons", "stamp_mood_faces", "stamp_numbers",
        "stamp_borders", "stamp_florals", "stamp_celestial",
        "ink_pad_black", "ink_pad_teal", "ink_pad_raspberry", "ink_pad_gray",
        "ink_pad_navy", "ink_pad_sage", "ink_pad_gold", "ink_pad_rainbow",
    ]),
    "writing": ((8.0, 22.0), (60, 250), (16.0, 6.0, 2.0), [
        *[f"fineliner_set_{n}" for n in
          ["black_03", "black_05", "gray_03", "assorted_6", "assorted_12",
           "pastel_6", "brights_6", "earth_6", "teal_mix_6", "warm_mix_6",
           "cool_mix_6", "document_3"]],
        *[f"brush_pen_{n}" for n in
          ["soft_black", "hard_black", "pastel_6", "brights_6", "earth_6",
           "metallic_4", "watercolor_6", "dual_tip_6", "dual_tip_12",
           "lettering_starter", "lettering_pro", "blender"]],
        *[f"marker_{n}" for n in
          ["highlighter_pastel_4", "highlighter_neon_4", "chisel_6",
           "fine_6", "acrylic_6", "acrylic_12", "chalk_4", "metallic_6",
           "pastel_12", "brights_12", "gray_tones_6", "skin_tones_6",
           "gel_white_3", "gel_gold_3", "outline_4", "glitter_6"]],
        *[f"pencil_{n}" for n in
          ["graphite_set_6", "graphite_set_12", "colored_12", "colored_24",
           "watercolor_12", "mechanical_05", "mechanical_07", "eraser_set"]],
    ]),
    "paints": ((12.0, 24.0), (150, 400), (20.0, 12.0, 2.5), [
        "watercolor_set_12", "watercolor_set_24", "watercolor_pastel_12",
        "watercolor_metallic_8", "gouache_set_12", "palette_ceramic",
        "palette_plastic_wells", "brush_set_round", "brush_set_detail",
        "water_brush_pens_3",
    ]),
    "stickers": ((6.0, 12.0), (20, 50), (15.0, 10.0, 0.3), [
        *[f"sticker_functional_{n}" for n in
          ["tabs_pastel", "tabs_brights", "labels_daily", "labels_weekly",
           "checkboxes", "arrows", "flags_mini", "numbers", "months",
           "days", "time_labels", "priority_dots", "budget_icons",
           "meal_icons", "fitness_icons", "cleaning_icons", "work_icons",
           "study_icons", "travel_icons", "health_icons", "moon_phases",
           "weather_set", "mood_faces", "habit_dots"]],
        *[f"sticker_deco_{n}" for n in
          ["florals", "botanical", "celestial", "ocean", "woodland",
           "coffee", "cats", "rainbow", "vintage_paper", "washi_strips",
           "gold_foil_accents", "silver_foil_accents", "watercolor_blobs",
           "quotes_motivation", "quotes_selfcare", "seasons_spring",
           "seasons_summer", "seasons_autumn", "seasons_winter",
           "holidays_mix", "birthday", "travel_stamps", "plants_pots",
           "mushrooms"]],
    ]),
    "washi_tape": ((7.0, 13.0), (30, 90), (10.0, 6.0, 2.0), [
        f"washi_{n}" for n in
        ["grid_teal", "grid_gray", "dots_pastel", "stripes_brights",
         "florals_spring", "florals_autumn", "celestial_navy", "ocean_waves",
         "woodland_animals", "coffee_beans", "cat_paws", "rainbow_soft",
         "gold_foil_thin", "silver_foil_thin", "vintage_script", "music_notes",
         "mountains", "leaves_sage", "raspberry_solid", "teal_solid",
         "plaid_warm", "plaid_cool", "constellation", "mixed_set_6"]
    ]),
    "bookmarks": ((6.0, 11.0), (15, 60), (18.0, 5.0, 0.5), [
        f"bookmark_{n}" for n in
        ["magnetic_florals", "magnetic_celestial", "magnetic_cats",
         "magnetic_ocean", "magnetic_set_4", "tassel_teal", "tassel_raspberry",
         "tassel_gold", "metal_feather", "metal_moon", "clip_arrow_set",
         "ruler_combo"]
    ]),
    "page_flags": ((5.0, 9.0), (20, 40), (12.0, 8.0, 1.0), [
        f"page_flags_{n}" for n in
        ["pastel_5", "brights_5", "earth_5", "transparent_8", "arrow_6",
         "tab_shaped_6", "date_strips", "priority_3", "neutral_gray",
         "teal_mix", "index_wide", "mixed_set_10"]
    ]),
    "sticky_notes": ((5.0, 10.0), (40, 120), (10.0, 10.0, 1.5), [
        f"sticky_notes_{n}" for n in
        ["square_pastel", "square_brights", "lined_large", "grid_medium",
         "transparent", "circle_dots", "arrow_shapes", "banner_shapes",
         "mini_cubes", "weekly_block", "meeting_block", "mixed_set_6"]
    ]),
    "clips_bands": ((5.0, 9.0), (25, 80), (12.0, 8.0, 1.5), [
        f"{n}" for n in
        ["binder_clips_gold_12", "binder_clips_teal_12", "paper_clips_shapes",
         "paper_clips_gold_50", "pen_loop_teal", "pen_loop_black",
         "elastic_bands_a5", "elastic_bands_a4", "corner_protectors",
         "book_weight_strip"]
    ]),
    "desk_accessories": ((9.0, 20.0), (100, 450), (20.0, 15.0, 5.0), [
        f"{n}" for n in
        ["pen_cup_bamboo", "pen_tray_felt", "washi_dispenser",
         "sticker_organizer_a5", "drawer_organizer_mini", "cable_clips_desk",
         "desk_mat_felt_small", "desk_mat_felt_large", "book_stand_bamboo",
         "magnifier_ruler", "light_pad_a5", "storage_pouch_canvas",
         "travel_case_pens", "travel_case_journal"]
    ]),
    "howto_books": ((11.0, 19.0), (250, 500), (23.0, 15.0, 1.5), [
        f"book_{n}" for n in
        ["bullet_method_starter", "bullet_method_advanced",
         "hand_lettering_basics", "hand_lettering_modern",
         "watercolor_basics", "watercolor_florals", "doodle_icons",
         "layout_ideas_2024"]
    ]),
    "gift_sets": ((18.0, 25.0), (400, 900), (28.0, 20.0, 5.0), [
        f"gift_set_{n}" for n in
        ["starter_journal_kit", "lettering_kit", "watercolor_kit",
         "sticker_lover_kit", "washi_lover_kit", "desk_upgrade_kit",
         "travel_journal_kit", "teacher_thanks_kit"]
    ]),
}


# explicit prefixes where 3-letter truncation would collide
_PREFIX_OVERRIDES = {"sticky_notes": "stn"}


def _build_long_tail(rng):
    rows = []
    for category, (price_rng, weight_rng, dims, slugs) in _LONG_TAIL.items():
        for slug in slugs:
            prefix = _PREFIX_OVERRIDES.get(category, category[:3])
            sku = f"ah_{prefix}_{slug}"
            name = slug.replace("_", " ").title()
            price = round(rng.uniform(*price_rng), 2)
            weight = rng.randint(*weight_rng)
            rows.append(_row(rng, sku, name, category, price, weight, dims))
    return rows


def _apply_lifecycle(rng, rows):
    """Mark ~30 SKUs discontinued with a date inside the period; the order
    generator stops sampling them after that date."""
    n_disc = 30
    for r in rng.sample(rows, n_disc):
        r["lifecycle"] = "discontinued"
        year = rng.choice([2024, 2024, 2025])  # discontinuations skew early
        month = rng.randint(1, 12) if year == 2024 else rng.randint(1, 9)
        r["discontinue_date"] = f"{year}-{month:02d}-28"
    return rows


def build_catalog(seed=42):
    rng = random.Random(seed)
    rows = build_journals(rng) + _build_long_tail(rng)
    return _apply_lifecycle(rng, rows)


def write_catalog(path, seed=42):
    import csv
    from pathlib import Path
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_catalog(seed)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
