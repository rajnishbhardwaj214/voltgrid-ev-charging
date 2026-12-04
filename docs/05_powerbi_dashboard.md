# Power BI dashboard notes
File: `powerbi/VoltGrid_EV_Dashboard.pbix` (Power BI Desktop). The data is loaded from `data/clean/` and stored inside the file, so it opens without the CSVs. Chart images are in `powerbi/charts/`.

## Page 1: Executive overview
KPI cards: charging attempts (128K), revenue (₹3.31 Cr), profit (₹60.2 L), utilization (9.7%), abandonment (14.8%), lost revenue (₹44.1 L), uptime (99.5%).
Visuals: abandonment % by city (Noida highest at 22.4%), station map, station status donut, monthly sales with abandonment % line.

## Page 2: Revenue and profitability
Revenue by city (Delhi ₹131 lakh, Gurugram ₹97 lakh, Noida ₹48 lakh), net margin % and net profit by station type (highway and mall strongest, fuel stations and residential negative), utilization vs net margin scatter by station, and a station-type table (sales, gross margin %, net profit).

## Page 3: Demand and customers
Charging attempts by weekday and hour (matrix heat map), share of attempts from 5 to 10 pm by station type (mall 42%), revenue by customer type (private EV owners ₹237 lakh, cab fleets ₹88 lakh, commercial 2W/3W ₹6 lakh), margin per kWh by offer, and average rating by wait time.

## Page 4: Operations and reliability
Headline: eight stations turn away over a third of customers; ten chargers cause 41% of downtime.
Visuals: abandonment % at the congested stations, downtime Pareto by charger rank, estimated revenue lost to walk-aways by station, downtime hours by fault type (with SLA breach %), and a table of the chargers with the most faults and down hours.

## How the pages connect to the analysis
- Abandonment, lost revenue and congested stations: SQL Q02, Q20, Q22 (see [SQL guide](04_sql_guide.md)).
- Downtime and chronic chargers: SQL Q10 and Q12.
- Profitability by station type: SQL Q23 and Q24, and the Excel model.

## Data model
Tables: stations, chargers, sessions, downtime_logs (plus customers, candidate_sites and dim_date in the clean data). Relationships are one-to-many, single direction: stations to chargers, chargers to sessions, chargers to downtime_logs.
