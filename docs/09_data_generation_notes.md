# Data generation notes: patterns built into the synthetic data
VoltGrid NCR is fictional and all data is synthetic (`python/01_generate_data.py`, seed 42). The patterns below were deliberately built into the generator so that the analysis can be checked against known answers. The analysis recovers them from the data; it does not show that the same patterns exist in a real EV network.
## Seeded patterns
1. **Station type shapes demand.** Mall: evening and weekend peaks. Office Park: weekday 9 to 10 am and 5 pm, very low weekends. Highway: afternoon and weekend travel peaks. Residential: night peak. Metro: commute peaks. Fuel stations: flat and low.
2. **Eight stations given extra demand and only 2 to 3 chargers:** Cyber Hub (Gurugram), Sector 18 (Noida), Saket (Delhi), Aerocity (Delhi), Golf Course Road (Gurugram), Kherki Daula NH-48 (Gurugram), Sector 62 (Noida), Udyog Vihar (Gurugram). Six of them became heavily congested; Saket and Kherki Daula (more DC capacity) did not. Two other small sites, Sector 44 and Sector 137, became congested on their own because long-dwell AC sessions block their few chargers.
3. **Ten dead stations** (demand multiplier 0.22): Ballabgarh (Faridabad), Mohan Nagar (Ghaziabad), Mundka (Delhi), Najafgarh (Delhi), Narela (Delhi), Neharpar (Faridabad), Pataudi Road (Gurugram), Sahibabad (Ghaziabad), Sector 86 (Faridabad), Sector 98 Expressway (Noida).
4. **Ten chronic-fault chargers** (about 28 faults a year each, mostly power module, overheating, communication): CH0001, CH0087, CH0109, CH0110, CH0112, CH0122, CH0140, CH0141, CH0154, CH0205.
5. **Twelve new stations** opened between Jan and Jul 2026 with a 90-day demand ramp and a 25% launch offer for 60 days: VoltGrid Lajpat Nagar, VoltGrid Karol Bagh, VoltGrid Rajouri Garden, VoltGrid Sector 137, VoltGrid Sector 16, VoltGrid Sohna Road, VoltGrid Sector 14, VoltGrid Vaishali, VoltGrid Siddharth Vihar, VoltGrid NIT, VoltGrid Sector 21C, VoltGrid Surajkund Road.
6. **Night Saver offer** (20% off, 23:00 to 05:59, Delhi and Noida, from 1 Mar 2026) raises night demand by a factor of 1.35 and lowers evening demand by 5%.
7. **Fleets** prefer DC, charge at night more often and get a 12% contract discount on DC sessions.
8. **Seasonality and growth:** 3.5% monthly organic growth, festive peaks in Oct and Nov, dips in Jan, May and Jun.
9. **Faults:** overheating and grid outages are more likely in May and June; Ghaziabad, Faridabad and tier-C sites have more grid outages; DC repairs have a 12 hour SLA and AC 24 hours.
10. **Queue model:** each arrival picks the charger that frees up first; if the wait exceeds a random patience (about 9 to 14 minutes) the driver abandons. Faults cut sessions short.
11. **Time-of-day electricity cost:** night 0.85x, evening 6 to 10 pm 1.15x.
12. **Residential AC sessions** keep the charger plugged in for about 7 hours on average.
13. **Raw data quality issues:** duplicates, mixed-case status, missing energy, energy typos, missing payment methods, GUEST customers, city name variants.

## What is not seeded (so any claim here would be a mistake)
Customer churn behaviour, price elasticity, the effect of ratings on demand, and real market numbers.
