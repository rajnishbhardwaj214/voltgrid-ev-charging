# Business Requirements Document (BRD)
**Project:** EV Charging Network Performance and Expansion Analysis | **Client (fictional):** VoltGrid NCR | **Version:** 1.0 | **Author:** Business Analyst

## 1. Executive summary
VoltGrid NCR grew monthly revenue by 73% between Nov 2025 and Oct 2026, but 14.8% of charging attempts end without a charge, 30 of 80 stations lose money after rent and maintenance, and a plan to add 50 chargers has no site-selection rule. This project delivers an analytics solution (SQL, Excel model, Power BI dashboard) and a site-scoring model so management can fix congestion, act on weak stations and invest in the right places.

## 2. Problem statement
Capacity is in the wrong places. A small group of stations turns customers away at peak hours, a larger group is barely used, and reliability problems are concentrated in a few chargers. Decisions are currently made without a single view of utilization, profit and unserved demand.

## 3. Business objectives
- BO1: Reduce abandonment at the 8 most congested stations from 36.7%.
- BO2: Identify and act on loss-making stations (30 today).
- BO3: Cut downtime concentrated in the 10 worst chargers (41% of downtime hours).
- BO4: Produce a ranked, payback-screened list of sites for the next 50 chargers.

## 4. Scope
| In scope | Out of scope |
|---|---|
| Session, charger, station, downtime data analysis | Hardware or vendor selection |
| KPI definitions, dashboards, scoring model | Tariff changes and power purchase agreements |
| Recommendations with cost-benefit | App or OCPP system changes |

## 5. Stakeholder requirements
| ID | Stakeholder | Requirement |
|---|---|---|
| SR1 | Head of Network Strategy | One-page view of revenue, profit, utilization, abandonment |
| SR2 | Network Operations | Ranked list of chargers by downtime with fault type and SLA breach |
| SR3 | Finance | Profit and loss by station including fixed costs, and payback for expansion |
| SR4 | Real Estate | Ranked candidate sites with the reasons behind each score |
| SR5 | Marketing | Before/after view of offers with a control group |

## 6. Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| FR1 | The solution shall clean raw session and station data and log every correction | Must |
| FR2 | It shall calculate utilization (charging hours / available hours) per charger and station | Must |
| FR3 | It shall flag stations as Congested, Underused, Loss-making or Healthy using thresholds that business users can change | Must |
| FR4 | It shall estimate revenue lost to abandoned attempts and to downtime | Must |
| FR5 | It shall report peak hours by station type and weekday vs weekend demand | Must |
| FR6 | It shall rank chargers by downtime and flag chronic-fault chargers | Must |
| FR7 | It shall score candidate sites with adjustable weights and apply a payback screen | Must |
| FR8 | The dashboard shall provide slicers for city, station type, month and charger type | Must |
| FR9 | It shall show offer performance (volume and margin per kWh) | Should |
| FR10 | It shall support drill-through from station to charger | Should |

## 7. Non-functional requirements
| ID | Requirement |
|---|---|
| NFR1 | Dashboard pages load in under 5 seconds on 130,000 session rows |
| NFR2 | Every KPI has a documented definition (see data dictionary) |
| NFR3 | All numbers are reproducible from the scripts with a fixed random seed |
| NFR4 | Excel assumptions are editable and recalculate without breaking formulas |
| NFR5 | Data is synthetic and labelled as such; no personal data |

## 8. Business rules
1. Utilization = charging hours / (operating hours - downtime hours).
2. A station is **Congested** if abandonment exceeds 25%; **Underused** if utilization is below 5%; **Loss-making** if gross margin minus rent and maintenance is below zero.
3. Fixed cost = (host rent + monthly maintenance of all chargers) x months in operation within the window.
4. Fleet contract discount is 12% on DC sessions of cab fleets. Night Saver is 20% for non-fleet sessions between 23:00 and 05:59 in Delhi and Noida from 1 Mar 2026. Launch offer is 25% for 60 days at new stations. Offers do not stack; the largest applies.
5. Repair SLA is 12 hours for DC chargers and 24 hours for AC chargers.
6. Estimated lost revenue per abandoned attempt = average kWh for the charger type x tariff.
7. A candidate site is funded in Phase 1 only if payback is within the threshold (72 months by default).

## 9. Acceptance criteria
| ID | Criterion |
|---|---|
| AC1 | Dashboard totals reconcile to SQL totals (revenue, attempts, abandonment rate) exactly |
| AC2 | Excel KPI_Summary matches SQL query Q01 and Q23 totals |
| AC3 | Changing a threshold on the Assumptions sheet updates station flags and site decisions |
| AC4 | Each insight cites the query or sheet it came from |
| AC5 | The site ranking sums to 50 proposed chargers and splits into Phase 1 and Phase 2 |

## 10. Success metrics (targets are proposals for management to confirm)
| Metric | Baseline | Proposed 6-month target |
|---|---|---|
| Abandonment at the 8 congested stations | 36.7% | below 20% |
| Network abandonment | 14.8% | below 10% |
| Loss-making stations | 30 | 20 or fewer |
| Downtime hours of worst 10 chargers | 41% of network | halve |
| DC repair SLA breaches | 19.4% | below 10% |

## 11. Process flow (current vs proposed)
```mermaid
flowchart LR
  A[Driver opens app / arrives] --> B{Charger free?}
  B -- Yes --> C[Plug in and charge]
  B -- No --> D{Wait acceptable?}
  D -- Yes --> C
  D -- No --> E[Abandon: revenue lost]
  C --> F{Fault during session?}
  F -- Yes --> G[Interrupted: rating drops, refund risk]
  F -- No --> H[Complete: bill + idle fee]
  E --> I[Proposed: waitlist, alerts, nearby-charger suggestion]
```

## 12. Use cases
**UC1: Operations manager reviews chronic chargers**
Actor: Network Operations Manager. Precondition: downtime logs loaded. Main flow: opens Reliability page, filters city, sorts chargers by downtime, drills into fault types and SLA breaches, exports the list for OEM escalation. Outcome: ten chargers escalated with evidence.

**UC2: Finance reviews station profitability**
Actor: Finance Analyst. Main flow: opens Revenue and Profit page, selects station type, reviews net profit and margin, filters to Loss-making, exports the list for rent renegotiation. Alternate flow: changes the underused threshold on the Assumptions sheet and re-checks the flag count.

**UC3: Strategy head chooses expansion sites**
Actor: Head of Network Strategy. Main flow: opens Expansion_Model, adjusts weights, reads rank, payback and decision, approves Phase 1 sites and sets the trigger for Phase 2. Outcome: funding decision with an audit trail.

## 13. Traceability
| Objective | Requirements | Deliverable |
|---|---|---|
| BO1 | FR2, FR3, FR4, FR5 | SQL Q20 to Q22, Dashboard page 4 |
| BO2 | FR2, FR3 | SQL Q23 and Q24, Excel Station_Summary |
| BO3 | FR6 | SQL Q10 to Q12, Excel Charger_Summary |
| BO4 | FR7 | SQL Q29, Excel Expansion_Model |
