select
    rental_date,
    count(*) as observed_hours,
    sum(casual_rentals) as casual_rentals,
    sum(registered_rentals) as registered_rentals,
    sum(total_rentals) as total_rentals
from {{ ref('fct_hourly_rentals') }}
group by rental_date
