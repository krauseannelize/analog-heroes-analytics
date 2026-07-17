create or replace table dim_product as
select
    sku,
    product_name,
    category,
    case category
        when 'journals'         then 'Journals'
        when 'desk_accessories' then 'Desk Accessories'
        when 'writing'          then 'Writing'
        when 'washi_tape'       then 'Washi Tape'
        when 'stickers'         then 'Stickers'
        when 'stamps_ink'       then 'Stamps & Ink'
        when 'clips_bands'      then 'Clips & Bands'
        when 'howto_books'      then 'How-to Books'
        when 'stencils'         then 'Stencils'
        when 'paints'           then 'Paints'
        when 'gift_sets'        then 'Gift Sets'
        when 'inserts'          then 'Inserts & Refills'
        when 'bookmarks'        then 'Bookmarks'
        when 'folders_binders'  then 'Folders & Binders'
        when 'sticky_notes'     then 'Sticky Notes'
        when 'page_flags'       then 'Page Flags'
        else category
    end                                              as category_label,
    case when category in ('journals', 'inserts')
         then 'Journals & Planner Inserts'
         else 'All Other Products' end               as seasonality_group,
    try_cast(price as double) as price,
    try_cast(unit_cost as double) as unit_cost,
    try_cast(weight_g as integer) as weight_g,
    try_cast(dim_l_cm as double) as dim_l_cm,
    try_cast(dim_w_cm as double) as dim_w_cm,
    try_cast(dim_h_cm as double) as dim_h_cm,
    try_cast(ship_cost_avg as double) as ship_cost_avg,
    size_tier,
    lifecycle,
    try_cast(case when trim(discontinue_date) = '' then null else discontinue_date end as date) as discontinue_date,
    round(try_cast(dim_l_cm as double) * try_cast(dim_w_cm as double) * try_cast(dim_h_cm as double) / 28316.85, 5) as cubic_feet
from (
    select * from read_csv_auto('data/catalog.csv', header = true, all_varchar = true)
);
