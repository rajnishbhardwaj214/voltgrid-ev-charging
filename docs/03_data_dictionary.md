# Data dictionary
All files are in `data/clean/` (cleaned) and `data/raw/` (as generated, with deliberate quality issues). Window: 1 Nov 2025 to 31 Oct 2026. All data is synthetic.

## sessions (one row per charging attempt, ~127,700 rows)
| Column | Meaning |
|---|---|
| session_id | Unique ID |
| customer_id | Customer, or GUEST when not logged in |
| charger_id, station_id | Charger and station used (or targeted, for abandoned attempts) |
| request_time | When the driver arrived or requested |
| plug_in_time, plug_out_time | Start and end of plug-in (blank for abandoned) |
| wait_time_min | Time waited before plugging in (or before giving up) |
| duration_min | Total plugged-in minutes |
| charging_min, idle_min | Minutes delivering energy, and plugged-in minutes after charging stopped |
| energy_kwh | Energy delivered |
| session_status | Completed, Interrupted, Abandoned |
| non_completion_reason | Long wait, Charger unavailable, Charger fault, Vehicle/BMS cut-off |
| customer_type | Private EV Owner, Cab Fleet, Commercial 2W/3W Fleet |
| tariff_per_kwh | Price per kWh at that charger |
| energy_charge | energy_kwh x tariff |
| discount_amount, offer_applied | Discount in INR and which offer gave it |
| idle_fee | Fee for staying plugged in after charging (DC only) |
| revenue | energy_charge - discount + idle_fee (ex-GST); 0 for abandoned |
| electricity_cost | Cost of energy, with time-of-day factor (night cheaper, 6 to 10 pm dearer) |
| payment_method | UPI, Card, App Wallet, RFID Card, Fleet Account, Unknown |
| rating | 1 to 5; present for a minority of sessions |
| estimated_lost_revenue | For abandoned attempts only: average kWh for charger type x tariff |
| net_margin_before_fixed | revenue - electricity_cost (added in cleaning) |

## stations (80)
station_id, station_name, city, area, station_type (Mall, Office Park, Highway, Residential Society, Metro/Public Parking, Fuel Station), install_date, monthly_host_rent, host_type, latitude and longitude (approximate, synthetic).

## chargers (225)
charger_id, station_id, charger_type (AC Slow 7.4kW, DC Fast 30kW, DC Fast 60kW), power_kw, connector_type, tariff_per_kwh, install_date, monthly_maintenance_cost.

## downtime_logs (~1,450 faults)
downtime_id, charger_id, station_id, fault_type, start_time, end_time, duration_hours, repair_cost (INR, parts cost not in the station P&L), reported_by, sla_hours (12 for DC, 24 for AC).

## customers (~5,350)
customer_id, customer_type, vehicle_type, primary_city, signup_date.

## candidate_sites (31)
site_id, city, area, site_type, nearest_station_id, nearest_station_distance_km, ev_density_index (0-100), traffic_index (0-100), competitor_chargers_2km, grid_ready (Y/N), est_monthly_rent.

## dim_date (365)
date, year, month_num, month_name, year_month, quarter, day_of_week, dow_num, is_weekend.

## Derived tables (data/summary/)
station_summary.csv and charger_summary.csv are aggregates used by the Excel workbook. metrics.json holds the numbers quoted in the insights.

## Data quality issues in the raw files (for the cleaning exercise)
Duplicate sessions, status labels in mixed case, missing energy_kwh, 10x energy typos, missing payment_method, missing customer_id, city name variants (Gurgaon, NOIDA, New Delhi), 'mall' in lower case. See `data/cleaning_log.json`.
