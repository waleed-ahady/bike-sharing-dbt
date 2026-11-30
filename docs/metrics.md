# Metric definitions

| Metric | Calculation |
| --- | --- |
| Rentals | Sum of `total_rentals` from the daily mart |
| Average per observed day | Total rentals divided by the number of dates in the selected period with data |
| Registered rental share | Registered rental count divided by total rental count |
| Observed hours | Number of hourly records in the selected period |
| Average rentals by hour | Sum of rentals for an hour and day type divided by its observed hours |
| Average rentals by weather | Sum of rentals in a weather category divided by the number of observed hours in that category |

`cnt` is the source total. `casual + registered` must equal it. The counts are not unique people or revenue. A registered customer may rent a bike more than once.

The hourly source does not contain every hour in the two-year period. The project leaves missing hours missing rather than guessing their values. The published daily totals are used to check that aggregating hourly records gives the same counts. The daily file is not added to the hourly counts, which would double-count rentals.

`workingday` means neither a weekend nor a public holiday. `temp` is kept in its original normalized scale. The dashboard does not convert it to degrees or infer causation from the weather categories.
