-- Per-SKU FBA adoption economics over the full 2-year window.
-- Assumptions (also in README): avg on-hand inventory = 1.5 months of
-- velocity; storage year = 9 months standard rate + 3 months Q4 rate.
create or replace table mart_fba_economics as
with sku_sales as (
    select
        f.sku,
        sum(f.quantity)                              as units_total,
        sum(f.quantity) / 24.0                       as units_per_month,
        sum(f.revenue)                               as revenue_total,
        sum(f.ship_cost)                             as ship_cost_total
    from fact_orders f
    group by f.sku
),
fees as (
    select * from read_csv_auto('data/reference/fba_fee_reference.csv',
                                header = true)
)
select
    p.sku,
    p.category,
    p.price,
    p.size_tier,
    s.units_total,
    round(s.units_per_month, 2)                      as units_per_month,
    round(s.revenue_total, 2)                        as revenue_total,
    round(s.ship_cost_total, 2)                      as ship_cost_total,
    round(s.units_total * fe.fulfillment_fee, 2)     as fba_fulfillment_cost,
    round(s.units_per_month * 1.5 * p.cubic_feet
          * (9 * fe.storage_rate_standard + 3 * fe.storage_rate_q4) * 2,
          2)                                         as fba_storage_cost,
    round(s.units_total * fe.fulfillment_fee
          + s.units_per_month * 1.5 * p.cubic_feet
          * (9 * fe.storage_rate_standard + 3 * fe.storage_rate_q4) * 2,
          2)                                         as fba_total_cost,
    round((s.ship_cost_total
           - (s.units_total * fe.fulfillment_fee
              + s.units_per_month * 1.5 * p.cubic_feet
              * (9 * fe.storage_rate_standard + 3 * fe.storage_rate_q4) * 2))
          / 2, 2)                                    as est_annual_savings,
    (s.ship_cost_total
     - (s.units_total * fe.fulfillment_fee
        + s.units_per_month * 1.5 * p.cubic_feet
        * (9 * fe.storage_rate_standard + 3 * fe.storage_rate_q4) * 2)) / 2
        > 100
    and s.units_per_month >= 20                      as is_fba_candidate
from sku_sales s
join dim_product p using (sku)
join fees fe using (size_tier)
where p.lifecycle = 'active';
