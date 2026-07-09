create or replace table dim_product as
select
    sku,
    product_name,
    category,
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
