-- Daily grain retained so the dashboard can filter by date.
select
    rental_date,
    rental_hour,
    is_working_day,
    count(*) as observed_hours,
    sum(total_rentals) as total_rentals,
    sum(casual_rentals) as casual_rentals,
    sum(registered_rentals) as registered_rentals
from {{ ref('fct_hourly_rentals') }}
group by rental_date, rental_hour, is_working_day
