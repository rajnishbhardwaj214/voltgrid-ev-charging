-- ============================================================
-- VoltGrid NCR | EV Charging Network Analysis | SQL query library
-- Dialect: SQLite (runs as-is in DB Browser for SQLite).
-- For MySQL: replace strftime('%Y-%m', x) with DATE_FORMAT(x,'%Y-%m'), MAX(a,b) with GREATEST(a,b),
--            julianday differences with DATEDIFF(). For SQL Server use FORMAT()/DATEDIFF().
-- Tables: stations, chargers, sessions, downtime_logs, customers, candidate_sites, dim_date
-- Window: 2025-11-01 to 2026-10-31. All data is synthetic.
-- ============================================================

-- ------------------------------------------------------------
-- Q01. Network KPI snapshot  [Basic]
-- Concepts: SELECT, aggregate functions, CASE-free ratios
-- Business significance: Single-line health check for the leadership deck: volume, revenue, energy, gross margin and the share of customers we fail to serve.
-- ------------------------------------------------------------
SELECT COUNT(*) AS charging_attempts,
       SUM(session_status = 'Completed') AS completed,
       SUM(session_status = 'Interrupted') AS interrupted,
       SUM(session_status = 'Abandoned') AS abandoned,
       ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(SUM(energy_kwh)) AS energy_kwh,
       ROUND(SUM(revenue - electricity_cost)) AS gross_margin_inr,
       ROUND(100.0 * SUM(revenue - electricity_cost) / SUM(revenue), 1) AS gross_margin_pct,
       ROUND(100.0 * SUM(session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions;

-- ------------------------------------------------------------
-- Q02. Session outcomes  [Basic]
-- Concepts: GROUP BY, window function for % share
-- Business significance: Shows how many attempts end in a billed session. Abandoned = lost revenue; Interrupted = a bad experience we caused.
-- ------------------------------------------------------------
SELECT session_status, COUNT(*) AS attempts,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_attempts
FROM sessions GROUP BY session_status ORDER BY attempts DESC;

-- ------------------------------------------------------------
-- Q03. Performance by city  [Basic]
-- Concepts: JOIN, GROUP BY, conditional aggregation
-- Business significance: Tells management which city is carrying the network and where abandonment is worst.
-- ------------------------------------------------------------
SELECT st.city, COUNT(DISTINCT st.station_id) AS stations, COUNT(*) AS attempts,
       ROUND(SUM(s.revenue)) AS revenue_inr,
       ROUND(SUM(s.revenue - s.electricity_cost)) AS gross_margin_inr,
       ROUND(100.0 * SUM(s.session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions s JOIN stations st USING (station_id)
GROUP BY st.city ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- Q04. Performance by station type  [Basic]
-- Concepts: JOIN, GROUP BY
-- Business significance: Station type (mall, office, highway...) is a site-selection lever: it shows which host categories earn the most per attempt.
-- ------------------------------------------------------------
SELECT st.station_type, COUNT(DISTINCT st.station_id) AS stations, COUNT(*) AS attempts,
       ROUND(SUM(s.revenue)) AS revenue_inr,
       ROUND(SUM(s.revenue) / COUNT(DISTINCT st.station_id)) AS revenue_per_station_inr,
       ROUND(100.0 * SUM(s.session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions s JOIN stations st USING (station_id)
GROUP BY st.station_type ORDER BY revenue_per_station_inr DESC;

-- ------------------------------------------------------------
-- Q05. Monthly trend  [Basic]
-- Concepts: Date functions (strftime), GROUP BY
-- Business significance: Checks growth and seasonality (festive peaks, summer dip) before setting targets.
-- ------------------------------------------------------------
SELECT strftime('%Y-%m', request_time) AS month,
       SUM(session_status <> 'Abandoned') AS billed_sessions,
       ROUND(SUM(energy_kwh)) AS energy_kwh,
       ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(100.0 * SUM(session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions GROUP BY month ORDER BY month;

-- ------------------------------------------------------------
-- Q06. Top 10 stations by revenue  [Basic]
-- Concepts: ORDER BY, LIMIT, JOIN
-- Business significance: Identifies the stations the business cannot afford to lose; also the first candidates for capacity expansion.
-- ------------------------------------------------------------
SELECT st.station_name, st.city, st.station_type, ROUND(SUM(s.revenue)) AS revenue_inr,
       SUM(s.session_status <> 'Abandoned') AS billed_sessions
FROM sessions s JOIN stations st USING (station_id)
GROUP BY st.station_id ORDER BY revenue_inr DESC LIMIT 10;

-- ------------------------------------------------------------
-- Q07. Revenue per charger per month by station  [Intermediate]
-- Concepts: Multiple joins, derived operating months
-- Business significance: Normalises revenue for the number of chargers and months in operation so new and small stations are compared fairly.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
)
SELECT st.station_name, st.city, st.station_type, COUNT(*) AS chargers,
       ROUND(SUM(k.revenue)) AS revenue_inr,
       ROUND(SUM(k.revenue) / SUM(k.operating_hours / 24.0 / 30.4375)) AS revenue_per_charger_month_inr
FROM charger_kpi k JOIN stations st USING (station_id)
GROUP BY st.station_id ORDER BY revenue_per_charger_month_inr DESC;

-- ------------------------------------------------------------
-- Q08. Utilization % by station  [Intermediate]
-- Concepts: CTEs, LEFT JOIN, COALESCE, ratio of sums
-- Business significance: Utilization (charging hours / available hours) is the core driver of profit for a charging network. This is the base for every 'which stations are underused' question.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
),
station_kpi AS (
  SELECT s.station_id, s.station_name, s.city, s.station_type, COUNT(*) AS chargers,
         SUM(k.charging_hours) AS charging_hours, SUM(k.available_hours) AS available_hours, SUM(k.down_hours) AS down_hours,
         SUM(k.revenue) AS revenue, SUM(k.elec_cost) AS elec_cost, SUM(k.sessions) AS sessions,
         100.0 * SUM(k.charging_hours) / SUM(k.available_hours) AS utilization_pct
  FROM charger_kpi k JOIN stations s USING (station_id) GROUP BY s.station_id
)
SELECT station_name, city, station_type, chargers, ROUND(utilization_pct, 1) AS utilization_pct,
       ROUND(revenue) AS revenue_inr
FROM station_kpi ORDER BY utilization_pct DESC;

-- ------------------------------------------------------------
-- Q09. Underused stations (bottom quintile)  [Intermediate]
-- Concepts: NTILE window function
-- Business significance: Flags the weakest 20% of stations so the ops team can decide: fix, relocate chargers, or exit.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
),
station_kpi AS (
  SELECT s.station_id, s.station_name, s.city, s.station_type, COUNT(*) AS chargers,
         SUM(k.charging_hours) AS charging_hours, SUM(k.available_hours) AS available_hours, SUM(k.down_hours) AS down_hours,
         SUM(k.revenue) AS revenue, SUM(k.elec_cost) AS elec_cost, SUM(k.sessions) AS sessions,
         100.0 * SUM(k.charging_hours) / SUM(k.available_hours) AS utilization_pct
  FROM charger_kpi k JOIN stations s USING (station_id) GROUP BY s.station_id
)
SELECT station_name, city, station_type, chargers, ROUND(utilization_pct,1) AS utilization_pct, ROUND(revenue) AS revenue_inr
FROM (SELECT *, NTILE(5) OVER (ORDER BY utilization_pct) AS quintile FROM station_kpi)
WHERE quintile = 1 ORDER BY utilization_pct;

-- ------------------------------------------------------------
-- Q10. Worst 10 chargers by downtime  [Intermediate]
-- Concepts: CTE, JOIN, ORDER BY
-- Business significance: Pinpoints chronic-fault chargers. Replacing 10 chargers is a far cheaper conversation than 'improve uptime'.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
)
SELECT k.charger_id, st.station_name, k.charger_type, k.fault_events,
       ROUND(k.down_hours) AS down_hours,
       ROUND(100.0 * k.down_hours / k.operating_hours, 1) AS downtime_pct
FROM charger_kpi k JOIN stations st USING (station_id)
ORDER BY k.down_hours DESC LIMIT 10;

-- ------------------------------------------------------------
-- Q11. Downtime by fault type and SLA breach  [Intermediate]
-- Concepts: JOIN, conditional aggregation
-- Business significance: Shows what breaks, how long it takes to fix, and how often we miss the repair SLA (12h for DC, 24h for AC).
-- ------------------------------------------------------------
SELECT fault_type, COUNT(*) AS events, ROUND(SUM(duration_hours)) AS total_hours,
       ROUND(AVG(duration_hours), 1) AS avg_hours_to_fix,
       ROUND(100.0 * SUM(duration_hours > sla_hours) / COUNT(*), 1) AS sla_breach_pct,
       ROUND(SUM(repair_cost)) AS repair_cost_inr
FROM downtime_logs GROUP BY fault_type ORDER BY total_hours DESC;

-- ------------------------------------------------------------
-- Q12. Estimated revenue lost to downtime (top 10 stations)  [Advanced]
-- Concepts: CTE chain, derived metric
-- Business significance: Converts downtime hours into rupees (hours down x revenue per available hour). Finance cares about rupees, not hours.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
),
station_kpi AS (
  SELECT s.station_id, s.station_name, s.city, s.station_type, COUNT(*) AS chargers,
         SUM(k.charging_hours) AS charging_hours, SUM(k.available_hours) AS available_hours, SUM(k.down_hours) AS down_hours,
         SUM(k.revenue) AS revenue, SUM(k.elec_cost) AS elec_cost, SUM(k.sessions) AS sessions,
         100.0 * SUM(k.charging_hours) / SUM(k.available_hours) AS utilization_pct
  FROM charger_kpi k JOIN stations s USING (station_id) GROUP BY s.station_id
)
SELECT station_name, city, ROUND(down_hours) AS down_hours,
       ROUND(down_hours * revenue / available_hours) AS est_revenue_lost_inr
FROM station_kpi ORDER BY est_revenue_lost_inr DESC LIMIT 10;

-- ------------------------------------------------------------
-- Q13. Attempts by hour of day  [Intermediate]
-- Concepts: strftime, CAST, GROUP BY
-- Business significance: The demand curve. Drives time-of-day pricing, staffing and where queues form.
-- ------------------------------------------------------------
SELECT CAST(strftime('%H', request_time) AS INTEGER) AS hour_of_day, COUNT(*) AS attempts,
       ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(100.0 * SUM(session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions GROUP BY hour_of_day ORDER BY hour_of_day;

-- ------------------------------------------------------------
-- Q14. Top 3 peak hours per station type  [Advanced]
-- Concepts: CTE, RANK() OVER (PARTITION BY ...)
-- Business significance: Each host type has its own peak. Pricing and offers should follow the peak of the site, not of the network.
-- ------------------------------------------------------------
WITH h AS (
  SELECT st.station_type, CAST(strftime('%H', s.request_time) AS INTEGER) AS hr, COUNT(*) AS attempts
  FROM sessions s JOIN stations st USING (station_id) GROUP BY 1, 2
), r AS (SELECT *, RANK() OVER (PARTITION BY station_type ORDER BY attempts DESC) AS rk FROM h)
SELECT station_type, hr AS hour_of_day, attempts, rk FROM r WHERE rk <= 3 ORDER BY station_type, rk;

-- ------------------------------------------------------------
-- Q15. Weekday vs weekend demand by station type  [Intermediate]
-- Concepts: JOIN to date dimension, normalising by day count
-- Business significance: Per-day comparison avoids the trap of comparing 5 weekdays to 2 weekend days.
-- ------------------------------------------------------------
SELECT st.station_type,
       ROUND(1.0 * SUM(d.is_weekend = 0) / (SELECT COUNT(*) FROM dim_date WHERE is_weekend = 0), 1) AS weekday_attempts_per_day,
       ROUND(1.0 * SUM(d.is_weekend = 1) / (SELECT COUNT(*) FROM dim_date WHERE is_weekend = 1), 1) AS weekend_attempts_per_day,
       ROUND((1.0 * SUM(d.is_weekend = 1) / (SELECT COUNT(*) FROM dim_date WHERE is_weekend = 1)) /
             (1.0 * SUM(d.is_weekend = 0) / (SELECT COUNT(*) FROM dim_date WHERE is_weekend = 0)), 2) AS weekend_to_weekday_ratio
FROM sessions s JOIN stations st USING (station_id) JOIN dim_date d ON date(s.request_time) = d.date
GROUP BY st.station_type ORDER BY weekend_to_weekday_ratio DESC;

-- ------------------------------------------------------------
-- Q16. Day-of-week x hour heatmap (network)  [Intermediate]
-- Concepts: Two-dimension GROUP BY
-- Business significance: Feeds the Power BI heatmap on the Operations page.
-- ------------------------------------------------------------
SELECT d.day_of_week, CAST(strftime('%H', s.request_time) AS INTEGER) AS hour_of_day, COUNT(*) AS attempts
FROM sessions s JOIN dim_date d ON date(s.request_time) = d.date
GROUP BY d.day_of_week, hour_of_day ORDER BY d.dow_num, hour_of_day;

-- ------------------------------------------------------------
-- Q17. Customer type economics  [Intermediate]
-- Concepts: GROUP BY, ratios
-- Business significance: Compares private owners, cab fleets and commercial 2W/3W fleets on volume, discount given and margin per kWh.
-- ------------------------------------------------------------
SELECT customer_type, COUNT(*) AS billed_sessions, ROUND(SUM(energy_kwh)) AS energy_kwh,
       ROUND(AVG(energy_kwh), 1) AS avg_kwh_per_session, ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(100.0 * SUM(discount_amount) / SUM(energy_charge), 1) AS discount_pct_of_energy_charge,
       ROUND(SUM(revenue - electricity_cost) / SUM(energy_kwh), 2) AS margin_per_kwh_inr
FROM sessions WHERE session_status <> 'Abandoned' GROUP BY customer_type ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- Q18. Repeat usage buckets  [Advanced]
-- Concepts: CTE, CASE WHEN bucketing, window share
-- Business significance: Shows how dependent revenue is on repeat users. Guest sessions are excluded because they cannot be linked.
-- ------------------------------------------------------------
WITH c AS (
  SELECT customer_id, COUNT(*) AS sessions, SUM(revenue) AS revenue
  FROM sessions WHERE customer_id <> 'GUEST' AND session_status <> 'Abandoned' GROUP BY customer_id)
SELECT CASE WHEN sessions = 1 THEN '1 session' WHEN sessions <= 3 THEN '2-3' WHEN sessions <= 9 THEN '4-9' ELSE '10+' END AS usage_bucket,
       COUNT(*) AS customers, SUM(sessions) AS sessions, ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS revenue_share_pct
FROM c GROUP BY usage_bucket ORDER BY MIN(sessions);

-- ------------------------------------------------------------
-- Q19. Offers and discounts: volume vs margin  [Intermediate]
-- Concepts: GROUP BY on offer, ratios
-- Business significance: Checks whether each offer brings volume that justifies the discount given.
-- ------------------------------------------------------------
SELECT offer_applied, COUNT(*) AS billed_sessions, ROUND(SUM(discount_amount)) AS discount_inr,
       ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(SUM(revenue - electricity_cost) / SUM(energy_kwh), 2) AS margin_per_kwh_inr
FROM sessions WHERE session_status <> 'Abandoned' GROUP BY offer_applied ORDER BY billed_sessions DESC;

-- ------------------------------------------------------------
-- Q20. Most congested stations (abandonment)  [Intermediate]
-- Concepts: HAVING, conditional aggregation
-- Business significance: Stations where customers leave without charging. This is demand we are already paying to acquire but failing to serve.
-- ------------------------------------------------------------
SELECT st.station_name, st.city, st.station_type, COUNT(*) AS attempts,
       ROUND(100.0 * SUM(s.session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct,
       ROUND(AVG(CASE WHEN s.wait_time_min > 0 THEN s.wait_time_min END), 1) AS avg_wait_min_when_waiting
FROM sessions s JOIN stations st USING (station_id)
GROUP BY st.station_id HAVING COUNT(*) >= 500 ORDER BY abandon_rate_pct DESC LIMIT 10;

-- ------------------------------------------------------------
-- Q21. Abandonment by hour and reason  [Advanced]
-- Concepts: Pivot with CASE WHEN
-- Business significance: Separates queue-driven abandonment (a capacity problem) from charger-unavailable abandonment (a reliability problem).
-- ------------------------------------------------------------
SELECT CAST(strftime('%H', request_time) AS INTEGER) AS hour_of_day,
       SUM(non_completion_reason = 'Long wait') AS left_due_to_long_wait,
       SUM(non_completion_reason = 'Charger unavailable') AS left_charger_unavailable,
       ROUND(100.0 * SUM(session_status = 'Abandoned') / COUNT(*), 1) AS abandon_rate_pct
FROM sessions GROUP BY hour_of_day ORDER BY hour_of_day;

-- ------------------------------------------------------------
-- Q22. Estimated revenue lost to abandonment (top 10 stations)  [Intermediate]
-- Concepts: SUM of estimate column, share of revenue
-- Business significance: Quantifies the prize for adding chargers at queue-heavy stations.
-- ------------------------------------------------------------
SELECT st.station_name, st.city, COUNT(DISTINCT s.charger_id) AS chargers_used,
       ROUND(SUM(s.estimated_lost_revenue)) AS est_lost_revenue_inr,
       ROUND(100.0 * SUM(s.estimated_lost_revenue) / SUM(s.revenue), 1) AS lost_as_pct_of_actual_revenue
FROM sessions s JOIN stations st USING (station_id)
GROUP BY st.station_id ORDER BY est_lost_revenue_inr DESC LIMIT 10;

-- ------------------------------------------------------------
-- Q23. Station profit and loss  [Advanced]
-- Concepts: Multi-CTE, fixed-cost allocation by operating months
-- Business significance: Revenue minus electricity minus rent and maintenance. The table every finance stakeholder asks for first.
-- ------------------------------------------------------------
WITH st AS (
  SELECT station_id, station_name, city, station_type, monthly_host_rent,
         (julianday('2026-11-01') - julianday(MAX(date(install_date), '2025-11-01'))) / 30.4375 AS months
  FROM stations),
mt AS (SELECT station_id, COUNT(*) AS chargers, SUM(monthly_maintenance_cost) AS maint FROM chargers GROUP BY station_id),
rv AS (SELECT station_id, SUM(revenue) AS revenue, SUM(electricity_cost) AS elec FROM sessions GROUP BY station_id)
SELECT st.station_name, st.city, st.station_type, mt.chargers, ROUND(rv.revenue) AS revenue_inr,
       ROUND(rv.elec) AS electricity_inr, ROUND((st.monthly_host_rent + mt.maint) * st.months) AS fixed_cost_inr,
       ROUND(rv.revenue - rv.elec - (st.monthly_host_rent + mt.maint) * st.months) AS net_profit_inr,
       CASE WHEN rv.revenue - rv.elec - (st.monthly_host_rent + mt.maint) * st.months < 0 THEN 'Loss-making' ELSE 'Profitable' END AS status
FROM st JOIN mt USING (station_id) JOIN rv USING (station_id) ORDER BY net_profit_inr;

-- ------------------------------------------------------------
-- Q24. Profit by station type  [Advanced]
-- Concepts: Subquery on the P&L
-- Business significance: Which host category actually makes money after fixed costs.
-- ------------------------------------------------------------
WITH st AS (
  SELECT station_id, station_type, monthly_host_rent,
         (julianday('2026-11-01') - julianday(MAX(date(install_date), '2025-11-01'))) / 30.4375 AS months FROM stations),
mt AS (SELECT station_id, SUM(monthly_maintenance_cost) AS maint FROM chargers GROUP BY station_id),
rv AS (SELECT station_id, SUM(revenue) AS revenue, SUM(electricity_cost) AS elec FROM sessions GROUP BY station_id),
p AS (SELECT st.station_type, rv.revenue, rv.elec, (st.monthly_host_rent + mt.maint) * st.months AS fixed
      FROM st JOIN mt USING (station_id) JOIN rv USING (station_id))
SELECT station_type, ROUND(SUM(revenue)) AS revenue_inr, ROUND(SUM(elec)) AS electricity_inr, ROUND(SUM(fixed)) AS fixed_cost_inr,
       ROUND(SUM(revenue - elec - fixed)) AS net_profit_inr,
       ROUND(100.0 * SUM(revenue - elec - fixed) / SUM(revenue), 1) AS net_margin_pct
FROM p GROUP BY station_type ORDER BY net_profit_inr DESC;

-- ------------------------------------------------------------
-- Q25. Fast vs slow chargers  [Advanced]
-- Concepts: CTE reuse, ratios per hour
-- Business significance: Compares earning power per available hour and per kWh for AC slow, DC 30kW and DC 60kW chargers.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
)
SELECT charger_type, COUNT(*) AS chargers,
       ROUND(SUM(revenue) / SUM(available_hours), 1) AS revenue_per_available_hour_inr,
       ROUND(SUM(revenue) / COUNT(*) / 12.0) AS revenue_per_charger_month_inr,
       ROUND(100.0 * SUM(charging_hours) / SUM(available_hours), 1) AS utilization_pct,
       ROUND((SUM(revenue) - SUM(elec_cost)) / NULLIF(SUM(revenue),0) * 100, 1) AS gross_margin_pct
FROM charger_kpi GROUP BY charger_type ORDER BY revenue_per_available_hour_inr DESC;

-- ------------------------------------------------------------
-- Q26. Night Saver offer: before vs after  [Advanced]
-- Concepts: CASE WHEN period split, control group comparison
-- Business significance: Compares night-time attempts in offer cities (Delhi, Noida) with control cities, before and after 1 March 2026. A simple difference-in-differences check.
-- ------------------------------------------------------------
WITH n AS (
  SELECT CASE WHEN st.city IN ('Delhi','Noida') THEN 'Offer cities' ELSE 'Control cities' END AS grp,
         CASE WHEN date(s.request_time) < '2026-03-01' THEN 'Before (Nov-Feb, 4 mo)' ELSE 'After (Mar-Oct, 8 mo)' END AS period,
         COUNT(*) AS night_attempts, SUM(s.revenue) AS revenue
  FROM sessions s JOIN stations st USING (station_id)
  WHERE CAST(strftime('%H', s.request_time) AS INTEGER) IN (23,0,1,2,3,4,5)
  GROUP BY 1, 2)
SELECT grp, period, night_attempts,
       ROUND(night_attempts / CASE WHEN period LIKE 'Before%' THEN 4.0 ELSE 8.0 END) AS night_attempts_per_month,
       ROUND(revenue / CASE WHEN period LIKE 'Before%' THEN 4.0 ELSE 8.0 END) AS night_revenue_per_month_inr
FROM n ORDER BY grp, period DESC;

-- ------------------------------------------------------------
-- Q27. Monthly revenue with running total and MoM growth  [Advanced]
-- Concepts: LAG, running SUM() OVER
-- Business significance: Standard executive trend view; also tests window-function fluency in interviews.
-- ------------------------------------------------------------
WITH m AS (SELECT strftime('%Y-%m', request_time) AS month, SUM(revenue) AS revenue FROM sessions GROUP BY month)
SELECT month, ROUND(revenue) AS revenue_inr,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct,
       ROUND(SUM(revenue) OVER (ORDER BY month)) AS running_total_inr
FROM m ORDER BY month;

-- ------------------------------------------------------------
-- Q28. Rank stations within each city  [Advanced]
-- Concepts: DENSE_RANK, share of partition total
-- Business significance: Gives each city head a league table and shows concentration of revenue in a few stations.
-- ------------------------------------------------------------
WITH r AS (
  SELECT st.city, st.station_name, SUM(s.revenue) AS revenue
  FROM sessions s JOIN stations st USING (station_id) GROUP BY st.station_id)
SELECT city, station_name, ROUND(revenue) AS revenue_inr,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY revenue DESC) AS rank_in_city,
       ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY city), 1) AS pct_of_city_revenue
FROM r ORDER BY city, rank_in_city;

-- ------------------------------------------------------------
-- Q29. Expansion inputs: candidate sites joined to nearby-station performance  [Advanced]
-- Concepts: JOIN of candidate table to computed KPIs
-- Business significance: Brings real demand signals (utilization and abandonment at the nearest station) next to site attributes. This feeds the Excel scoring model.
-- ------------------------------------------------------------
WITH charger_base AS (
  SELECT c.charger_id, c.station_id, c.charger_type, c.monthly_maintenance_cost,
         (julianday('2026-11-01') - julianday(MAX(date(c.install_date), '2025-11-01'))) * 24.0 AS operating_hours
  FROM chargers c
),
downtime AS (
  SELECT charger_id, SUM(duration_hours) AS down_hours, COUNT(*) AS fault_events
  FROM downtime_logs GROUP BY charger_id
),
usage AS (
  SELECT charger_id,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN charging_min END) / 60.0 AS charging_hours,
         SUM(CASE WHEN session_status <> 'Abandoned' THEN 1 ELSE 0 END) AS sessions,
         SUM(revenue) AS revenue, SUM(electricity_cost) AS elec_cost
  FROM sessions GROUP BY charger_id
),
charger_kpi AS (
  SELECT b.*, COALESCE(d.down_hours,0) AS down_hours, COALESCE(d.fault_events,0) AS fault_events,
         COALESCE(u.charging_hours,0) AS charging_hours, COALESCE(u.sessions,0) AS sessions,
         COALESCE(u.revenue,0) AS revenue, COALESCE(u.elec_cost,0) AS elec_cost,
         b.operating_hours - COALESCE(d.down_hours,0) AS available_hours
  FROM charger_base b LEFT JOIN downtime d USING (charger_id) LEFT JOIN usage u USING (charger_id)
),
station_kpi AS (
  SELECT s.station_id, s.station_name, s.city, s.station_type, COUNT(*) AS chargers,
         SUM(k.charging_hours) AS charging_hours, SUM(k.available_hours) AS available_hours, SUM(k.down_hours) AS down_hours,
         SUM(k.revenue) AS revenue, SUM(k.elec_cost) AS elec_cost, SUM(k.sessions) AS sessions,
         100.0 * SUM(k.charging_hours) / SUM(k.available_hours) AS utilization_pct
  FROM charger_kpi k JOIN stations s USING (station_id) GROUP BY s.station_id
)
SELECT cs.site_id, cs.city, cs.area, cs.site_type, st.station_name AS nearest_station,
       ROUND(sk.utilization_pct, 1) AS nearest_utilization_pct,
       ROUND(100.0 * ab.abandon_rate, 1) AS nearest_abandon_rate_pct,
       cs.ev_density_index, cs.traffic_index, cs.competitor_chargers_2km, cs.grid_ready, cs.est_monthly_rent
FROM candidate_sites cs
JOIN stations st ON st.station_id = cs.nearest_station_id
JOIN station_kpi sk ON sk.station_id = cs.nearest_station_id
JOIN (SELECT station_id, AVG(session_status = 'Abandoned') AS abandon_rate FROM sessions GROUP BY station_id) ab
  ON ab.station_id = cs.nearest_station_id
ORDER BY nearest_abandon_rate_pct DESC;

-- ------------------------------------------------------------
-- Q30. New station ramp-up  [Advanced]
-- Concepts: Date arithmetic, cohort-style month index
-- Business significance: Shows how fast stations opened in 2026 build volume, and what launch discounts cost.
-- ------------------------------------------------------------
SELECT CAST((julianday(date(s.request_time)) - julianday(date(st.install_date))) / 30 AS INTEGER) AS months_since_launch,
       COUNT(DISTINCT st.station_id) AS stations, COUNT(*) AS attempts,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT st.station_id)) AS attempts_per_station,
       ROUND(100.0 * SUM(s.discount_amount) / NULLIF(SUM(s.energy_charge),0), 1) AS discount_pct
FROM sessions s JOIN stations st USING (station_id)
WHERE date(st.install_date) > '2025-11-01' AND date(s.request_time) >= date(st.install_date)
GROUP BY months_since_launch ORDER BY months_since_launch;

-- ------------------------------------------------------------
-- Q31. Top 10% of customers: revenue share  [Advanced]
-- Concepts: NTILE(10)
-- Business significance: Concentration check. If a few customers (mostly fleets) drive revenue, retention of those accounts is a priority.
-- ------------------------------------------------------------
WITH c AS (SELECT customer_id, SUM(revenue) AS revenue FROM sessions WHERE customer_id <> 'GUEST' AND session_status <> 'Abandoned' GROUP BY customer_id),
d AS (SELECT *, NTILE(10) OVER (ORDER BY revenue DESC) AS decile FROM c)
SELECT decile, COUNT(*) AS customers, ROUND(SUM(revenue)) AS revenue_inr,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1) AS revenue_share_pct
FROM d GROUP BY decile ORDER BY decile;

-- ------------------------------------------------------------
-- Q32. Active and new customers by month  [Advanced]
-- Concepts: CTE, COUNT DISTINCT with CASE
-- Business significance: A simple retention view. Note: customers first seen in Nov 2025 are all 'new' because the data window starts then.
-- ------------------------------------------------------------
WITH f AS (SELECT customer_id, MIN(strftime('%Y-%m', request_time)) AS first_month
           FROM sessions WHERE customer_id <> 'GUEST' AND session_status <> 'Abandoned' GROUP BY customer_id)
SELECT strftime('%Y-%m', s.request_time) AS month,
       COUNT(DISTINCT s.customer_id) AS active_customers,
       COUNT(DISTINCT CASE WHEN f.first_month = strftime('%Y-%m', s.request_time) THEN s.customer_id END) AS new_customers
FROM sessions s JOIN f USING (customer_id)
WHERE s.session_status <> 'Abandoned' GROUP BY month ORDER BY month;
