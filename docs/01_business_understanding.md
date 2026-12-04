# Phase 1: Business Understanding

**Company (fictional):** VoltGrid NCR, a public EV charging network of 80 stations and 225 chargers across Delhi, Noida, Gurugram, Ghaziabad and Faridabad.
**Analyst role:** Business Analyst reporting to the Head of Network Strategy.

## 1. Business model
VoltGrid earns a per-kWh charging fee, plus idle fees when a vehicle stays plugged in after charging. Customers are private EV owners, cab fleets (contract discount) and commercial 2W/3W fleets.
Costs are electricity (cheaper at night, dearer in the 6 pm to 10 pm peak), host rent (mall, office park, highway plaza, society, metro parking, fuel station), maintenance and repairs.
Most costs are fixed, so **utilization drives profit**: an idle charger still costs money, and a queue means customers leave and revenue is lost.

## 2. Business problem
1. Some stations are barely used while others have long queues at peak hours.
2. Some chargers fail repeatedly and no one has linked this to money lost.
3. Management plans to add 50 chargers but has no data-backed rule for where.

## 3. Objectives (measured against baselines from the data)
| Objective | Baseline (this dataset) | Measure |
|---|---|---|
| Reduce walk-aways at congested stations | 36.7% abandonment at the 8 busiest stations | Abandonment rate |
| Lift the weakest stations or stop the losses | 30 of 80 stations loss-making | Stations with net profit below zero |
| Raise charger availability where it matters | 41% of downtime hours from 10 chargers | Downtime hours of worst 10 chargers |
| Decide where the next 50 chargers go | No scoring rule today | Ranked site list with payback |

## 4. Stakeholder analysis
| Stakeholder | Interest | Influence | What they need from this project |
|---|---|---|---|
| Head of Network Strategy (sponsor) | Growth and ROI | High | Where to invest and where to stop |
| Network Operations | Uptime, repair speed | High | Which chargers fail and why |
| Finance | Payback, margin | High | Profit per station, capex case |
| Real Estate / Partnerships | Site deals, host rent | Medium | Ranked candidate sites, rent renegotiation list |
| Marketing / Pricing | Offers, app usage | Medium | Did Night Saver and launch offers work? |
| Fleet Sales | Contract customers | Medium | Fleet demand by hour and site |
| EV drivers and fleet operators | Availability, fair price | Low (but critical) | Shorter queues, working chargers |

## 5. Scope
**In scope:** utilization, peak hours, downtime, revenue and profit per charger and station, abandonment, offers, candidate-site scoring.
**Out of scope:** hardware selection, power purchase agreements, app development, changing tariffs, real SBI or any real company data.

## 6. Assumptions
- Data is synthetic (seed 42), 12 months, 1 Nov 2025 to 31 Oct 2026.
- Fixed costs are host rent and monthly maintenance only; overheads, depreciation and tax are excluded.
- Lost revenue from walk-aways is an estimate (average kWh for the charger type x tariff).
- Capex per charger and payback inputs are illustrative.

## 7. Risks
| Risk | Mitigation |
|---|---|
| Synthetic data looks unrealistic | Document the generator and its seeded patterns; state the limitation plainly |
| Too many metrics hide the story | Stay with the 10 business questions |
| Station type and location effects get mixed up | Compare within station type before concluding |
| Missing ratings (62% of completed sessions) bias satisfaction results | Report coverage and describe results as "responders only" |
| Expansion recommendation becomes opinion | Use a scoring model with weights and a payback screen |

## 8. The 10 business questions
1. Which stations are underused, and what do they have in common?
2. What are the peak and off-peak hours by city and station type?
3. Which chargers have the most downtime, and what breaks?
4. What is revenue per charger by station type?
5. Fast vs slow chargers: which earns more?
6. Which stations lose money after electricity, rent and maintenance?
7. Do queues cause customers to leave, and what does it cost?
8. How much revenue depends on fleets?
9. Did the Night Saver offer shift demand profitably?
10. Where should the next 50 chargers go?
