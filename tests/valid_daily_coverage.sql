select * from {{ ref('mart_daily_rentals') }}
where observed_hours not between 1 and 24
