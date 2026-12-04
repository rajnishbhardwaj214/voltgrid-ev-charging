# SQL guide
All 32 queries are in `sql/queries.sql` with the business significance above each. Results are saved in `sql/results/`. The database is `data/ev_network.db` (SQLite). Open it with DB Browser for SQLite, or run `python python/03_sql_queries.py`.

## Query index
| Query | Title | Level | Concepts |
|---|---|---|---|
| Q01 | Network KPI snapshot | Basic | SELECT, aggregate functions, CASE-free ratios |
| Q02 | Session outcomes | Basic | GROUP BY, window function for % share |
| Q03 | Performance by city | Basic | JOIN, GROUP BY, conditional aggregation |
| Q04 | Performance by station type | Basic | JOIN, GROUP BY |
| Q05 | Monthly trend | Basic | Date functions (strftime), GROUP BY |
| Q06 | Top 10 stations by revenue | Basic | ORDER BY, LIMIT, JOIN |
| Q07 | Revenue per charger per month by station | Intermediate | Multiple joins, derived operating months |
| Q08 | Utilization % by station | Intermediate | CTEs, LEFT JOIN, COALESCE, ratio of sums |
| Q09 | Underused stations (bottom quintile) | Intermediate | NTILE window function |
| Q10 | Worst 10 chargers by downtime | Intermediate | CTE, JOIN, ORDER BY |
| Q11 | Downtime by fault type and SLA breach | Intermediate | JOIN, conditional aggregation |
| Q12 | Estimated revenue lost to downtime (top 10 stations) | Advanced | CTE chain, derived metric |
| Q13 | Attempts by hour of day | Intermediate | strftime, CAST, GROUP BY |
| Q14 | Top 3 peak hours per station type | Advanced | CTE, RANK() OVER (PARTITION BY ...) |
| Q15 | Weekday vs weekend demand by station type | Intermediate | JOIN to date dimension, normalising by day count |
| Q16 | Day-of-week x hour heatmap (network) | Intermediate | Two-dimension GROUP BY |
| Q17 | Customer type economics | Intermediate | GROUP BY, ratios |
| Q18 | Repeat usage buckets | Advanced | CTE, CASE WHEN bucketing, window share |
| Q19 | Offers and discounts: volume vs margin | Intermediate | GROUP BY on offer, ratios |
| Q20 | Most congested stations (abandonment) | Intermediate | HAVING, conditional aggregation |
| Q21 | Abandonment by hour and reason | Advanced | Pivot with CASE WHEN |
| Q22 | Estimated revenue lost to abandonment (top 10 stations) | Intermediate | SUM of estimate column, share of revenue |
| Q23 | Station profit and loss | Advanced | Multi-CTE, fixed-cost allocation by operating months |
| Q24 | Profit by station type | Advanced | Subquery on the P&L |
| Q25 | Fast vs slow chargers | Advanced | CTE reuse, ratios per hour |
| Q26 | Night Saver offer: before vs after | Advanced | CASE WHEN period split, control group comparison |
| Q27 | Monthly revenue with running total and MoM growth | Advanced | LAG, running SUM() OVER |
| Q28 | Rank stations within each city | Advanced | DENSE_RANK, share of partition total |
| Q29 | Expansion inputs: candidate sites joined to nearby-station performance | Advanced | JOIN of candidate table to computed KPIs |
| Q30 | New station ramp-up | Advanced | Date arithmetic, cohort-style month index |
| Q31 | Top 10% of customers: revenue share | Advanced | NTILE(10) |
| Q32 | Active and new customers by month | Advanced | CTE, COUNT DISTINCT with CASE |

## How to study
1. Read the business question, write your own query without looking, then compare with the saved one.
2. Run it, then check the number against `sql/results/Qxx.csv`.
3. Explain the result in one sentence, as you would to a manager.

## Practice (write these yourself)
1. Abandonment rate per charger type and per hour band (morning, afternoon, evening, night).
2. Top 5 customers by revenue per city, using `ROW_NUMBER()`.
3. Stations whose utilization is below the average of their station type (subquery or window `AVG() OVER`).
4. Month-over-month change in abandonment rate by city (`LAG`).
5. Chargers whose faults are above twice the average for their charger type.
6. Share of revenue from the top 5 stations in each city.
7. Customers who charged in at least 6 of 12 months (retention).
8. Sessions where wait time exceeded 20 minutes and the customer still completed, by station.
9. Revenue lost to abandonment as a percentage of revenue, per station type.
10. Rewrite Q23 using a view and then query the view.

## Dialect notes
SQLite is used. For MySQL: `DATE_FORMAT`, `GREATEST`, `DATEDIFF`. For SQL Server: `FORMAT`, `DATEDIFF`, `IIF`. Window functions work in all three modern versions.
