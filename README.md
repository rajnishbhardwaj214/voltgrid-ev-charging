# EV Charging Network Performance and Expansion Analysis (Delhi NCR)

**A Business Analyst portfolio project** | SQL · Excel · Power BI · Python

> **Note:** VoltGrid NCR is a fictional company and all data is synthetic, generated with a fixed random seed. The aim is to show the analysis method end to end. Findings are illustrative, not market facts.

## The business problem
VoltGrid NCR runs 80 public charging stations (225 chargers) across Delhi, Noida, Gurugram, Ghaziabad and Faridabad. Management wants to add **50 more chargers** but has no rule for where. Some stations turn customers away, many are barely used, and a few chargers fail repeatedly.

**Questions answered:** Which stations are underused? What are the peak hours? Which chargers cause downtime? What is revenue per charger? Which stations lose money? Where should the next 50 chargers go?

## Headline findings
| # | Finding | Evidence |
|---|---|---|
| 1 | **14.8% of charging attempts end in a walk-away**, worth about ₹44.1 lakh (13.3% of revenue), almost all due to queues | SQL Q02, Q22 |
| 2 | **8 congested stations** turn away 36.7% of attempts and account for ₹23.4 lakh of the loss | SQL Q20 |
| 3 | **30 of 80 stations lose money** after rent and maintenance; all 9 fuel stations and 15 residential sites are among them | SQL Q23, Q24 |
| 4 | **10 chargers cause 41% of downtime hours**, but downtime costs far less than queues (about ₹3.5 lakh vs ₹44.1 lakh) | SQL Q10, Q12 |
| 5 | Demand peaks 5 pm to 10 pm (30.6% of attempts) and each site type has its own peak | SQL Q13 to Q16 |
| 6 | Night Saver lifted night demand about 25% vs control cities, but the data does not show it pays for itself | SQL Q26 |
| 7 | **The data supports about 15 new chargers now (5 sites, about ₹72.5 lakh), not 50**; hold 35 behind a trigger | Excel Expansion_Model |

![Monthly revenue and abandonment](charts/01_monthly_revenue_abandonment.png)
![Demand heatmap](charts/02_demand_heatmap.png)
![Lost revenue by station](charts/04_lost_revenue_by_station.png)
![Profit by station type](charts/06_profit_by_station_type.png)
![Expansion ranking](charts/07_expansion_ranking.png)

## Power BI dashboard
A 4-page report built on the cleaned data: **Executive overview**, **Revenue and profitability**, **Demand and customers**, **Operations and reliability**. Open `powerbi/VoltGrid_EV_Dashboard.pbix` in Power BI Desktop (free). Notes on each page are in [docs/05_powerbi_dashboard.md](docs/05_powerbi_dashboard.md).

![KPI cards](powerbi/charts/01_kpi_cards.png)
![Abandonment by city](powerbi/charts/02_abandonment_by_city.png)
![Congested stations](powerbi/charts/11_congested_stations_abandonment.png)
![Downtime Pareto](powerbi/charts/12_downtime_pareto.png)

## What is in this repository
```
data/raw/            Generated CSVs with deliberate data quality issues
data/clean/          Cleaned CSVs used by SQL, Excel and Power BI
data/summary/        Station and charger aggregates, metrics.json
data/ev_network.db   SQLite database built from data/clean
python/              01 generate data, 02 clean, 03 SQL runner, 04 metrics, 05 charts, 06 Excel model
sql/queries.sql      32 queries with business significance; sql/results/ has outputs
excel/               EV_Charging_Analysis.xlsx (formula-driven model)
charts/              PNG charts used in this README
powerbi/             VoltGrid_EV_Dashboard.pbix (4-page report) and images of its charts
docs/                Business understanding, BRD, data dictionary, SQL guide, Power BI notes, insights, recommendations, presentation outline
```

## Documents
1. [Business understanding](docs/01_business_understanding.md)
2. [BRD](docs/02_BRD.md)
3. [Data dictionary](docs/03_data_dictionary.md)
4. [SQL guide and query index](docs/04_sql_guide.md)
5. [Power BI dashboard notes](docs/05_powerbi_dashboard.md)
6. [19 business insights](docs/06_insights.md)
7. [Recommendations and roadmap](docs/07_recommendations.md)
8. [Presentation outline](docs/08_presentation_outline.md)
9. [Data generation notes (patterns seeded in the synthetic data)](docs/09_data_generation_notes.md)

## How to reproduce
```bash
pip install pandas numpy matplotlib openpyxl
python python/01_generate_data.py      # writes data/raw (seed 42)
python python/02_clean_data.py         # writes data/clean and data/ev_network.db
python python/03_sql_queries.py        # runs 32 queries, writes sql/results
python python/04_metrics_and_tables.py # summary tables and metrics.json
python python/05_charts_and_expansion.py
python python/06_build_excel.py
```
Open `data/ev_network.db` in DB Browser for SQLite to run `sql/queries.sql` yourself.

## Method in brief
- **Data:** 127,676 charging attempts, 225 chargers, 1,447 faults, 5,350 customers, 31 candidate sites, 12 months.
- **Cleaning:** duplicates, label standardisation, imputing energy from billed charge, GUEST customers; every fix logged.
- **Metrics:** utilization = charging hours / available hours; net profit = gross margin - (rent + maintenance) x months; lost revenue = abandoned attempts x average kWh x tariff.
- **Expansion model:** weighted score (demand pressure 35%, EV density 20%, traffic 15%, competition 10%, grid 10%, rent 10%) plus a 72-month payback screen.

## Limitations
Synthetic data, one year, no overheads or depreciation, assumed capex, estimated lost revenue (assumes walk-aways do not return), ratings available for a minority of sessions, and findings that depend on patterns seeded by the generator. Re-run with real data before acting.

## Author
Rajnish Sharma | Aspiring Business Analyst | Noida
