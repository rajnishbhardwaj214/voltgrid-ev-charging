# Recommendations and action plan

## Prioritisation
| # | Action | Type | Impact | Effort | Owner |
|---|---|---|---|---|---|
| 1 | Waitlist and queue alerts at the 8 congested stations | Quick win | Medium | Low | Product |
| 2 | Idle fees and unplug reminders for AC at congested sites | Quick win | Medium | Low | Pricing / Ops |
| 3 | Escalate the 10 chronic chargers to OEM warranty or AMC | Quick win | Medium | Low | Network Ops |
| 4 | Add one DC 30kW charger at the congested stations, starting with Cyber Hub and Sector 18 (about 5-year payback) | High impact | Medium | Medium | Network Strategy |
| 5 | Fund Phase 1 expansion: 5 sites, 15 chargers | High impact | High | Medium | Real Estate |
| 6 | Relocate chargers from the weakest stations; renegotiate or exit fuel-station sites | High impact | Medium | Medium | Real Estate / Finance |
| 7 | A/B test Night Saver depth and launch offers | Quick win | Medium | Low | Marketing |
| 8 | Time-of-day pricing by station type | Long term | Medium | Medium | Pricing |
| 9 | Fleet account programme with night DC bundles | Long term | High | Medium | Fleet Sales |
| 10 | Staged capital release for the other 35 chargers using trigger rules | Long term | High | Low | Finance |

## Cost-benefit (assumptions flagged; all figures are for this synthetic dataset)
**Quick wins (low cost).** Waitlist and AC idle fees are configuration changes in the existing app (assumed one-off cost ₹2 to 5 lakh). Escalating the 10 worst chargers carries no capex; their repair parts cost was ₹16.2 lakh last year, so avoiding repeat failures under warranty is the saving. Idle and waitlist benefits come from recovering part of the ₹23.4 lakh lost at the 8 busiest stations; every 10% recovered is about ₹2.3 lakh of revenue.

**Add one DC 30kW charger at each of 6 congested stations (no new rent).** Assumptions: capex ₹8 lakh per charger, 70% of lost revenue recaptured but capped at one existing charger's revenue, gross margin 52.9%, maintenance ₹30,000 a year.
| Station | Chargers today | Est. lost revenue / yr | Recaptured revenue | Net contribution / yr | Payback |
|---|---|---|---|---|---|
| Cyber Hub | 2 | ₹5.2 lakh | ₹3.7 lakh | ₹1.6 lakh | 4.9 years |
| Sector 18 | 2 | ₹5.2 lakh | ₹3.6 lakh | ₹1.6 lakh | 5.0 years |
| Aerocity | 3 | ₹3.0 lakh | ₹2.0 lakh | ₹0.7 lakh | 10.9 years |
| Sector 62 | 3 | ₹2.9 lakh | ₹1.9 lakh | ₹0.7 lakh | 11.1 years |
| Udyog Vihar | 3 | ₹2.8 lakh | ₹1.9 lakh | ₹0.7 lakh | 11.2 years |
| Golf Course Road | 3 | ₹2.8 lakh | ₹1.9 lakh | ₹0.7 lakh | 11.0 years |

Six chargers cost ₹48 lakh and contribute about ₹6.2 lakh a year, so paybacks are long. This is the honest finding: congestion is real but adding hardware pays back slowly at current volumes, so pair capacity with queue management and idle rules first.

**Phase 1 new sites.** Five sites, 15 chargers, about ₹72.5 lakh capex, payback 25 to 54 months under a 70% haircut on the nearest station's contribution (Excel Expansion_Model). Phase 2 (35 chargers) stays unfunded until the trigger is met.

**Relocation.** The 16 weakest stations hold 40 chargers and ₹24.3 lakh of fixed cost for 11.9% of revenue. Moving even 10 DC chargers (assumed ₹1 lakh each to relocate) to Phase 1 sites avoids buying new units at ₹6 to 10 lakh each.

**Fuel stations.** All nine lose money (₹7.1 lakh combined). Moving to revenue-share rent or exiting removes the loss.

## Implementation roadmap
| Window | Actions | KPI to watch |
|---|---|---|
| Days 0 to 30 | OEM escalation for 10 chargers; AC idle-fee design; waitlist spec; fuel-station rent review | Worst-10 downtime hours; abandonment at 8 stations |
| Days 30 to 90 | Launch waitlist and idle fees; start Night Saver A/B test; add 1 DC charger at the best 2 congested stations | Abandonment, idle minutes, night incremental margin |
| Months 3 to 6 | Phase 1 sites go live; relocate chargers from weakest stations; pre-summer cooling checks | Phase 1 utilization, payback tracking, SLA breach % |
| Months 6 to 12 | Review Phase 2 trigger; time-of-day pricing; fleet account programme | Abandonment above 25% for 3 months at nearby stations, fleet retention |

## Risks to the plan
Synthetic data is not a forecast; the haircut and capex are assumptions; walk-away revenue is an estimate. Re-run the model with real data before committing capital.
