create or replace table dim_date as
select
    d::date                                          as date_key,
    extract(year from d)                             as year,
    extract(quarter from d)                          as quarter,
    'Q' || extract(quarter from d)                   as quarter_label,
    extract(year from d) || ' Q' || extract(quarter from d) as year_quarter,
    extract(month from d)                            as month,
    strftime(d, '%B')                                as month_name,
    extract(day from d)                              as day,
    strftime(d, '%A')                                as weekday,
    extract(isodow from d) in (6, 7)                 as is_weekend,
    extract(month from d) in (10, 11, 12)            as is_q4,
    case when extract(month from d) in (10, 11, 12)
         then 2.40 else 0.85 end                     as fba_storage_rate
from generate_series(date '2024-01-01', date '2025-12-31',
                     interval 1 day) as t(d);
