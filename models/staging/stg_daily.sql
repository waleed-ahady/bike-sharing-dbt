select
    cast(dteday as date) as rental_date,
    cast(casual as integer) as casual_rentals,
    cast(registered as integer) as registered_rentals,
    cast(cnt as integer) as total_rentals
from {{ source('bike_raw', 'day') }}
