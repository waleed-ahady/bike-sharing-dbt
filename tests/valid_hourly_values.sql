select *
from {{ ref('stg_hourly') }}
where rental_hour not between 0 and 23
   or season_code not between 1 and 4
   or temperature_normalized is null
   or total_rentals < 0
   or casual_rentals < 0
   or registered_rentals < 0
   or total_rentals <> casual_rentals + registered_rentals
   or temperature_normalized not between 0 and 1
