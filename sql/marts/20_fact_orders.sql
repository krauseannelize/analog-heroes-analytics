create or replace table fact_orders as
select
    s.order_line_id,
    s.amazon_order_id,
    s.purchase_ts::date                              as date_key,
    s.sku,
    s.ship_state                                     as state_code,
    s.quantity,
    s.item_price,
    s.item_tax,
    s.shipping_price,
    s.item_promo_discount,
    s.item_price - s.item_promo_discount             as revenue,
    p.ship_cost_avg * s.quantity                     as ship_cost
from stg_orders s
join dim_product p using (sku);
