-- A full join also catches dates missing from either side.
select
    coalesce(h.rental_date, d.rental_date) as rental_date,
    h.total_rentals as calculated_total,
    d.total_rentals as published_total
from {{ ref('mart_daily_rentals') }} h
full outer join {{ ref('stg_daily') }} d using (rental_date)
where h.rental_date is null or d.rental_date is null
   or h.total_rentals <> d.total_rentals
   or h.casual_rentals <> d.casual_rentals
   or h.registered_rentals <> d.registered_rentals
