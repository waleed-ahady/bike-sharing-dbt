select
    cast(instant as integer) as hour_id,
    cast(dteday as date) as rental_date,
    cast(hr as integer) as rental_hour,
    cast(season as integer) as season_code,
    cast(workingday as integer) = 1 as is_working_day,
    case weathersit
        when '1' then 'Clear / partly cloudy'
        when '2' then 'Mist / cloudy'
        when '3' then 'Light rain / snow'
        when '4' then 'Severe weather'
    end as weather,
    cast(temp as double) as temperature_normalized,
    cast(casual as integer) as casual_rentals,
    cast(registered as integer) as registered_rentals,
    cast(cnt as integer) as total_rentals
from {{ source('bike_raw', 'hour') }}
