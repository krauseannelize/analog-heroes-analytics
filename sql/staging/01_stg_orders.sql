-- Staging: rename to snake_case, cast types, STRIP PII.
-- PII columns (buyer-email, buyer-name, ship-address-1, tracking-number)
-- are deliberately not selected: nothing downstream ever sees them.
create or replace view stg_orders as
select
    "merchant-order-id"                              as order_line_id,
    "amazon-order-id"                                as amazon_order_id,
    cast("purchase-date" as timestamp)               as purchase_ts,
    cast("shipment-date" as timestamp)               as shipment_ts,
    sku,
    "product-name"                                   as product_name,
    cast("quantity-shipped" as integer)              as quantity,
    cast("item-price" as double)                     as item_price,
    cast("item-tax" as double)                       as item_tax,
    cast("shipping-price" as double)                 as shipping_price,
    cast("item-promotion-discount" as double)        as item_promo_discount,
    "ship-city"                                      as ship_city,
    "ship-state"                                     as ship_state,
    "ship-country"                                   as ship_country,
    carrier,
    "ship-service-level"                             as ship_service_level,
    "fulfillment-channel"                            as fulfillment_channel,
    "sales-channel"                                  as sales_channel
from read_csv_auto('data/raw/orders_2*.csv', header = true, union_by_name = true);
