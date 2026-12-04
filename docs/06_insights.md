# Business insights (19)
Every insight is derived from the generated dataset. Each cites the query or sheet used. "Why" explains the mechanism supported by the data; where the generator itself builds in a pattern, the text says so. Because the data is synthetic, treat the findings as a demonstration of method.

## 1. Gross margin is healthy, but net margin after rent and maintenance is much thinner
- **What the data shows:** Revenue is ₹3.31 crore with gross margin 52.9%. After host rent and maintenance the network keeps ₹60.9 lakh (18.4% of revenue), before overheads, depreciation and tax.
- **Why it is happening:** Electricity takes about 47% of revenue and fixed site costs another 35%. Fixed cost is incurred whether or not a charger is used.
- **Business impact:** A small drop in utilization quickly turns a station loss-making; profit depends on a minority of busy stations.
- **What management should do:** Manage the network by utilization and net profit per station, not by revenue alone.
- **How to measure improvement:** Net margin %, utilization %
- **Source:** KPI_Summary (Excel), SQL Q01 and Q23

## 2. 30 of 80 stations lose money, almost all residential societies and fuel stations
- **What the data shows:** 30 stations (37.5%) are loss-making: 15 residential, 9 fuel (all nine fuel stations), 3 office, 2 metro/public, 1 mall. Their combined loss is ₹11.8 lakh, against ₹72.6 lakh earned by profitable stations.
- **Why it is happening:** Fuel stations net margin is -51.9% and residential -2.8%: low demand per site against fixed rent and maintenance. In this data the fuel stations are on the outskirts, which is where demand is lowest (a pattern, not proof of cause).
- **Business impact:** Fuel stations alone lose ₹7.1 lakh a year.
- **What management should do:** Renegotiate fuel-station rent to revenue share or exit; for residential sites use idle fees and rent caps.
- **How to measure improvement:** Loss-making stations, net profit by station type
- **Source:** SQL Q23, Q24

## 3. Average utilization is low and a weak tail drags on capital
- **What the data shows:** Network utilization is 9.7% (median station 8.0%). The 16 weakest stations (bottom quintile, utilization at or below 5.1%) hold 40 chargers (18% of the fleet) and ₹24.3 lakh of fixed cost but only 11.9% of revenue. Nine of them are fuel stations.
- **Why it is happening:** Demand is concentrated at malls, offices, highways and metro parking; outer fuel and residential sites have too few EVs nearby (the generator also makes the outskirts low-demand, so confirm with real EV registration data).
- **Business impact:** Capital tied up in about 40 chargers earns little; these stations net ₹-2.9 lakh (negative).
- **What management should do:** Relocate DC chargers from the weakest sites to Phase 1 expansion sites before buying new ones.
- **How to measure improvement:** Utilization of bottom-quintile stations; chargers relocated
- **Source:** SQL Q08, Q09

## 4. A few congested stations turn away more than a third of customers
- **What the data shows:** The 8 stations above the 25% abandonment threshold produce 14.1% of revenue, yet 36.7% of attempts there end in a walk-away. Six are large hubs: Cyber Hub (38.9%), Aerocity (37.1%), Sector 62 and Udyog Vihar (36.4%), Sector 18 (36.2%) and Golf Course Road (35.7%). Two are smaller: Sector 137 (residential) and Sector 44 (office).
- **Why it is happening:** The large hubs have only 2 to 3 chargers against strong demand, and the office and residential sites rely on AC chargers that stay occupied for hours per session.
- **Business impact:** Estimated ₹23.4 lakh of revenue lost at these 8 stations in 12 months.
- **What management should do:** Add fast chargers on-site (no new rent), plus a waitlist and idle-fee rules.
- **How to measure improvement:** Abandonment rate at the 8 stations
- **Source:** SQL Q20 to Q22; Excel Station_Summary status flag

## 5. Unserved demand is worth about 13% of revenue and is a queue problem, not a reliability problem
- **What the data shows:** 18,877 attempts (14.8%) were abandoned, worth an estimated ₹44.1 lakh (13.3% of revenue). Over 99% came from long waits; only ₹0.2 lakh came from chargers being unavailable.
- **Why it is happening:** Customers leave when the wait exceeds their patience (median about 9 to 14 minutes in the simulation). The estimate uses average kWh x tariff and assumes none of these customers return, so treat it as an upper-bound indicator.
- **Business impact:** Capacity at the right stations is the largest revenue lever in the data.
- **What management should do:** Prioritise capacity and queue management over uptime programmes.
- **How to measure improvement:** Abandonment rate, estimated lost revenue
- **Source:** SQL Q02, Q22; Excel KPI_Summary

## 6. Growth is outrunning capacity: abandonment rose as revenue grew
- **What the data shows:** Monthly revenue grew from ₹22.6 lakh (Nov 2025) to ₹39.0 lakh (Oct 2026), up 73%, helped by 12 new stations and the festive season. Abandonment rose from 13.6% to 18.1%.
- **Why it is happening:** Demand is growing at the same stations that are already full; new stations opened elsewhere.
- **Business impact:** If the trend continues, more of the growth will be lost to queues.
- **What management should do:** Tie expansion to abandonment triggers, and place capacity where queues are, not only where new demand is forecast.
- **How to measure improvement:** Monthly abandonment vs revenue
- **Source:** SQL Q05, Q27

## 7. Demand peaks sharply, and each site type has its own peak
- **What the data shows:** 30.6% of attempts fall between 5 pm and 10 pm. Mall peak is 19:00 to 20:00, offices 09:00 to 10:00 and 17:00, highways 15:00 to 17:00, residential 22:00 to 00:00. The network peak is Friday at 18:00. Malls get 1.78x weekday demand on weekends; offices only 0.21x.
- **Why it is happening:** Peaks follow how each site is used: commute, shopping, travel and overnight parking.
- **Business impact:** A single network-wide price or offer wastes off-peak capacity and does not relieve peak queues.
- **What management should do:** Set pricing and offers by site type and time of day.
- **How to measure improvement:** Peak-hour share, weekend/weekday ratio
- **Source:** SQL Q13 to Q16; Excel Hourly_Heatmap

## 8. Long-dwell AC charging blocks capacity at residential and office sites
- **What the data shows:** At residential societies the average AC session keeps the charger plugged in for about 7.1 hours and 55.0% of plugged-in time is idle after charging finishes. Sector 137 (residential, Noida) loses 34.9% of attempts with an average wait of about 4 hours for those who waited. Across DC sessions, 24.7% stay plugged in more than 10 minutes after charging; idle fees bring in only ₹4.0 lakh (1.2% of revenue).
- **Why it is happening:** Idle fees exist for DC only, so AC users have no reason to unplug.
- **Business impact:** Idle time at constrained sites directly converts to walk-aways.
- **What management should do:** Introduce AC idle fees with a grace period at congested sites; send unplug reminders.
- **How to measure improvement:** Idle minutes per session, abandonment at AC-heavy sites
- **Source:** SQL Q20; data/clean/sessions.csv

## 9. A few chargers cause a large share of downtime
- **What the data shows:** Network uptime is 99.5% on average, which hides concentration: the 10 worst chargers account for 41.5% of downtime hours and ₹16.2 lakh of repair parts cost (of ₹34.5 lakh in total). Eight chargers are above the 4% downtime flag.
- **Why it is happening:** Repeated power-module, overheating and communication faults on the same units.
- **Business impact:** Targeted action on 10 chargers moves the whole reliability number.
- **What management should do:** Escalate these chargers to the OEM under warranty or the maintenance contract; replace only repeat failures out of warranty.
- **How to measure improvement:** Downtime hours of worst 10 chargers
- **Source:** SQL Q10; Excel Charger_Summary

## 10. In rupee terms, downtime costs far less than queues
- **What the data shows:** Estimated revenue lost to downtime is about ₹3.5 lakh versus ₹44.1 lakh lost to walk-aways. Repair parts cost is ₹34.5 lakh.
- **Why it is happening:** Chargers are down only about 0.5% of operating hours on average and low-utilization chargers lose little when down.
- **Business impact:** An expensive uptime programme would not pay back through recovered revenue alone.
- **What management should do:** Keep reliability work targeted (insight 9) and focus investment on capacity.
- **How to measure improvement:** Lost revenue, repair cost
- **Source:** SQL Q12

## 11. DC repairs miss the SLA far more often than AC repairs, and heat and grid faults follow a seasonal and regional pattern
- **What the data shows:** 13.1% of faults exceed the repair SLA: 19.4% for DC (12h) against 1.0% for AC (24h). Overheating faults breach in 42.7% of cases and power-module failures in 29.9%. 31.5% of overheating faults happen in May and June (two of twelve months). Grid outage hours per charger are 17.4 in Ghaziabad and 14.0 in Faridabad against 5.6 in Noida.
- **Why it is happening:** DC repairs need parts and specialist visits; summer heat stresses DC power electronics; outer cities have less reliable grid supply.
- **Business impact:** Slow DC repairs hit the highest-earning chargers.
- **What management should do:** Stock critical spares for DC, schedule pre-summer cooling checks, and review grid-backup options for outer cities.
- **How to measure improvement:** DC SLA breach %, overheating events in May to June
- **Source:** SQL Q11

## 12. Highways and malls earn the profit; fuel stations and residential sites do not
- **What the data shows:** Net margin by station type: highway 39.1%, mall 24.0%, metro/public parking 16.3%, office 12.5%, residential -2.8%, fuel stations -51.9%. The 5 highway stations earn ₹27.3 lakh, more than the 24 residential and 9 fuel stations lose combined.
- **Why it is happening:** Highway sessions are longer, higher kWh, DC-heavy and priced about ₹3 per kWh higher; there is little queueing there.
- **Business impact:** Site type is a strong predictor of profit and should be part of the expansion rule.
- **What management should do:** Weight site type and nearby demand in site selection; avoid fuel-station and low-density residential sites without strong evidence.
- **How to measure improvement:** Net margin by site type
- **Source:** SQL Q24

## 13. DC fast chargers earn far more per charger than AC, but AC chargers are the busiest
- **What the data shows:** Revenue per charger-month: DC 60kW ₹28,513, DC 30kW ₹17,572, AC ₹6,740. Time-based utilization shows the opposite order: AC 13.3%, DC 30kW 5.9%, DC 60kW 4.7%.
- **Why it is happening:** A DC charger sells more kWh per hour, so it earns more even when mostly idle; AC chargers look busy because cars stay plugged in for hours.
- **Business impact:** Utilization alone is a misleading metric for mixed charger fleets.
- **What management should do:** Report revenue per available hour next to utilization, and add DC where queues form.
- **How to measure improvement:** Revenue per available hour by charger type
- **Source:** SQL Q25

## 14. Fleets are a fifth of sessions but over a quarter of revenue, and they dominate the top customers
- **What the data shows:** Cab fleets are 22.0% of billed sessions and 26.6% of revenue. The top 10% of customers bring 40.5% of revenue and 65% of them are fleet vehicles. The 12% fleet discount costs ₹10.5 lakh, yet margin per kWh is ₹9.14 against ₹9.52 for undiscounted sessions.
- **Why it is happening:** Fleet vehicles charge more kWh per session, mostly at DC chargers, and at night.
- **Business impact:** Losing a few fleet accounts would hit revenue noticeably.
- **What management should do:** Assign account owners to fleet customers and offer night DC bundles at sites with spare capacity.
- **How to measure improvement:** Fleet revenue share, fleet retention
- **Source:** SQL Q17, Q31

## 15. Night Saver lifted night demand, but the data does not show it pays for itself
- **What the data shows:** Night-time attempts per month in Delhi and Noida rose 1.79x after 1 March 2026, against 1.44x in control cities, a relative lift of about 25%. The offer cost ₹3.2 lakh in discounts. The extra attempts above the control trend (about 2,308) are worth roughly ₹2.2 lakh in gross margin, in the same range as the discount cost. Night electricity is cheaper (₹6.73 per kWh against ₹9.12 in the evening peak).
- **Why it is happening:** A 20% discount attracts night charging, but also discounts sessions that would have happened anyway. This is a before/after comparison with a control group, not a randomised test.
- **Business impact:** The offer may be roughly break-even; a deeper discount than needed gives margin away.
- **What management should do:** Run an A/B test of 10 to 15% versus 20% at stations with low night utilization before extending the offer.
- **How to measure improvement:** Incremental night margin minus discount cost
- **Source:** SQL Q19, Q26

## 16. Launch offers did not obviously drive the ramp-up
- **What the data shows:** Twelve stations opened between January and July 2026. Attempts per station per month rose from 62 in the first month to about 130 by month 3. The 25% launch discount applied for the first 60 days and cost ₹1.5 lakh, but volume kept rising after it ended (117 in month 2, 130 in month 3).
- **Why it is happening:** New stations build awareness over time; the data cannot separate the discount effect from natural ramp-up.
- **Business impact:** A smaller discount may deliver the same ramp.
- **What management should do:** Pilot a 10 to 15% launch offer at the next openings.
- **How to measure improvement:** Attempts per new station in months 1 to 3, discount cost
- **Source:** SQL Q30

## 17. Waiting and breakdowns hurt satisfaction
- **What the data shows:** Among rated completed sessions, the average rating is 4.45 with no wait, 4.22 after waiting 11 to 30 minutes and 3.39 after 30 minutes or more. Sessions interrupted by a fault average 2.02. Only 38% of completed sessions carry a rating.
- **Why it is happening:** Long waits and interrupted sessions are the most direct bad experiences; the rating drop is steep above 30 minutes.
- **Business impact:** Ratings only capture people who stayed. Walk-aways never rate, so the true damage is larger.
- **What management should do:** Track wait time as a service KPI, and prompt for ratings more consistently.
- **How to measure improvement:** Average rating by wait band, rating coverage
- **Source:** data/clean/sessions.csv (rating, wait_time_min)

## 18. Noida and Gurugram need capacity; Faridabad and Ghaziabad do not
- **What the data shows:** Abandonment by city: Noida 22.4%, Gurugram 18.3%, Delhi 11.3%, Ghaziabad 9.1%, Faridabad 3.1%. Delhi has 28 stations and 40% of revenue.
- **Why it is happening:** The congested stations sit in Gurugram and Noida business and retail hubs.
- **Business impact:** Adding chargers in Faridabad or Ghaziabad at current volumes would add capacity where nobody is waiting.
- **What management should do:** Direct Phase 1 capacity to Gurugram and Noida hubs.
- **How to measure improvement:** City-level abandonment
- **Source:** SQL Q03

## 19. The data supports about 15 new chargers now, not 50
- **What the data shows:** Scoring 31 candidate sites on nearby demand pressure, EV density, traffic, competition, grid readiness and rent, then screening for payback within 72 months, leaves 5 sites and 15 chargers (about ₹72.5 lakh capex) as Phase 1. The remaining 35 of the proposed 50 chargers sit at sites where payback is much longer or negative under the stated assumptions.
- **Why it is happening:** Many high-score sites are next to congested stations, but a new site carries its own rent and the nearby station's lost revenue supports only a few chargers.
- **Business impact:** Funding all 50 now would put capital into sites that may not repay it.
- **What management should do:** Fund Phase 1 now and release Phase 2 when the trigger is met (nearby abandonment above 25% for 3 months) or when rent is renegotiated.
- **How to measure improvement:** Payback months, abandonment at nearby stations
- **Source:** Excel Expansion_Model; SQL Q29

