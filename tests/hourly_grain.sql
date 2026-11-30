select rental_date, rental_hour, count(*) as records
from {{ ref('stg_hourly') }}
group by rental_date, rental_hour
having count(*) > 1
