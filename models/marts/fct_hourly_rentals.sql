-- Keep the source grain: one row per observed date and hour.
select
    hour_id,
    rental_date,
    rental_hour,
    cast(rental_date as timestamp) + rental_hour * interval '1 hour' as rental_at,
    season_code,
    is_working_day,
    weather,
    temperature_normalized,
    casual_rentals,
    registered_rentals,
    total_rentals
from {{ ref('stg_hourly') }}
