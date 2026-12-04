# Management presentation outline (10 slides)
Build in PowerPoint or Google Slides from this outline. Paste the Power BI screenshots and the charts in `charts/`.

1. **Title:** EV Charging Network Performance and Expansion Analysis, VoltGrid NCR
2. **Executive summary:** ₹3.31 crore revenue, 14.8% of attempts walk away, 30 of 80 stations loss-making, data supports 15 new chargers now (not 50). Three actions.
3. **The business problem:** capacity is in the wrong places (congested vs idle), reliability concentrated in few chargers, no site-selection rule.
4. **Approach:** data (127,676 sessions, 225 chargers, 1,447 faults), cleaning, SQL (32 queries), Excel model, Power BI, scoring model.
5. **Finding 1, congestion:** 8 stations hold 14.1% of revenue and lose ₹23.4 lakh. Chart: `04_lost_revenue_by_station.png`.
6. **Finding 2, weak stations:** 30 loss-making stations, fuel stations -52% net margin. Chart: `06_profit_by_station_type.png`, `03_station_utilization.png`.
7. **Finding 3, reliability:** 10 chargers cause 41% of downtime; downtime costs less than queues. Chart: `05_downtime_pareto.png`.
8. **Finding 4, demand patterns and offers:** peaks by site type, fleets, Night Saver unproven. Chart: `02_demand_heatmap.png`.
9. **Recommendations and expected impact:** quick wins, Phase 1 (15 chargers, ₹72.5 lakh), Phase 2 trigger. Chart: `07_expansion_ranking.png`.
10. **Roadmap, risks, next steps:** 0 to 12 month plan, assumptions to validate with real data, decisions needed.

**Speaker tip:** lead with the decision ("fund 15 chargers now, hold 35"), then show the evidence. Keep one message per slide.
