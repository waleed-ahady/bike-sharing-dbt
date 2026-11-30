select
    rental_date,
    weather,
    count(*) as observed_hours,
    sum(total_rentals) as total_rentals
from {{ ref('fct_hourly_rentals') }}
group by rental_date, weather
