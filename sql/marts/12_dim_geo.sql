create or replace table dim_geo as
select state_code, state_name, region, pop_weight
from read_csv_auto('data/reference/us_states.csv', header = true);
