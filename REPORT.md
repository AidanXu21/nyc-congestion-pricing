# Travel in Manhattan after congestion pricing began

**February–May 2024 compared with February–May 2025**  
NYC Congestion Pricing Analysis Sources · Research report · Version 1.0.0

Estimated inbound subway travel rose by **about 59,785 trips a day** in the first four full months after tolling began, compared with the same months a year earlier. During those months, both Metropolitan Transportation Authority (MTA) models showed fewer miles driven inside the Congestion Relief Zone. The size of that decline depended on the model.

The combined taxi and for-hire vehicle result was much smaller and changed sign across data sources. The MTA’s published series rose **1.18%**. A reconstruction from cleaned trip records fell **0.51%** over the same dates. Both sources show Yellow taxis gaining trips and high-volume for-hire services losing them.

**What can we conclude?** More estimated subway trips ended in the district while modeled driving mileage fell. The data cannot establish how much the toll contributed to either change. They also cannot tell us whether the same travelers switched modes or how benefits and costs were distributed across households.

## What the study compares

New York began [congestion tolling on January 5, 2025](https://www.mta.info/document/165006#page=76). January therefore combines four days before launch with the first weeks of tolling. The principal comparison starts February 1 and ends May 31 in each year. It reduces seasonal differences and uses the full 121 days in 2024 and 120 days in 2025 wherever the data permit. Two supplementary taxi comparisons use equal numbers of days.

The central business district (CBD) has different operational boundaries for roads, subway stations and taxi zones. For roadway counts, the MTA distinguishes entries into the Congestion Relief Zone (CRZ) from traffic on excluded roadways. The study uses the MTA’s 65 designated station complexes for subway destinations and 38 designated taxi zones for trip endpoints. Crossing events, passenger trips and miles measure different things. They cannot be summed into a total number of travelers.

| Main measure | Daily average in 2024 | Daily average in 2025 | Change |
|---|---:|---:|---:|
| Estimated subway trips into the CBD | 791,356 | 851,141 | +7.55% |
| Miles driven inside the CRZ, aggregated GPS model | 3,218,189 | 3,099,809 | −3.68% |
| Miles driven inside the CRZ, connected vehicle model | 2,790,687 | 2,415,968 | −13.43% |
| Inbound taxi and for-hire trips, MTA series | 72,863 | 73,725 | +1.18% |
| Inbound taxi and for-hire trips, cleaned TLC sample | 72,477 | 72,106 | −0.51% |

*All five rows cover February–May. Daily levels are rounded after calculation. The two mileage rows estimate the same quantity using different data. The two taxi rows allow a same-date comparison across sources.*

## 1. Subway travel rose in all four months

The MTA estimates how many subway trips begin outside the CBD station set and end inside it. It infers destinations from travel patterns. The analysis weights each estimate for a particular weekday and departure hour by how often that weekday occurred in the month. It then divides the resulting trip total by calendar days.

The estimated total grew from **95.75 million** trips in the 2024 period to **102.14 million** in 2025, despite one fewer calendar day. The daily rate rose by 6.39% in February, 7.43% in March, 9.98% in April and 6.22% in May.

![Mean daily inbound subway estimates rise from 651,791 in 2022 to 771,309 in 2023, 791,356 in 2024 and 851,141 in 2025.](figures/01-subway.png)

**Growth predates the toll.** The same seasonal measure rose 18.34% between 2022 and 2023, then 2.60% between 2023 and 2024. The 2025 increase was larger than the preceding year’s gain and smaller than the one before that. A simple continuation of either earlier growth rate would produce a very different estimate of what might have happened without tolling.

The separate regional series also shows growth across several systems. Average daily ridership rose 8.28% across the MTA subway system, 14.53% on MTA buses, 9.51% on the Long Island Rail Road and 7.01% on Metro-North. The systemwide subway increase was slightly larger than the inbound estimate. Those series cover different trips and use different methods, so subtracting one growth rate from another would not isolate a toll effect.

**Evidence** · [Monthly subway estimates](results/subway_monthly.csv) · [Four-month comparisons](results/subway_comparisons.csv) · [Regional ridership](results/regional_transit.csv) · [MTA 2025 origin–destination data](https://data.ny.gov/d/y2qv-fytt)

## 2. Road mileage fell, with considerable variation between models

A car can enter the district and travel fewer miles inside it. A vehicle can also enter repeatedly. That makes distance traveled and detector counts useful for different questions.

The aggregated GPS model estimates about **118,380 fewer miles per day** inside the CRZ. The connected vehicle model estimates about **374,719 fewer miles per day**. Both show lower mileage on excluded roads as well. The estimates agree on direction, but the second estimates a decline more than three times as large as the first in miles.

![CRZ daily mileage fell 3.68% in the aggregated GPS model and 13.43% in the connected vehicle model. Excluded-road mileage fell 2.36% and 7.46%.](figures/02-road-mileage.png)

The MTA’s combined CRZ index fell from 102.77 to 94.11, a **relative decline of 8.42%**. The publisher sets each model’s January 2024 level to 100 and averages the resulting indices. The index has no unit of miles. The distance between the models is a measure of how much the choice of model matters. A statistical confidence interval would require different evidence. The study does not measure speed or minutes saved.

### What the detectors recorded

From January 5 through May 31, 2025, detectors recorded **72,345,641 CRZ entries** and **9,610,677 excluded-roadway entries**. Together these sum to **81,956,318 CBD entry events** over 147 days, about 557,526 per day. A single vehicle may appear multiple times. These counts cannot establish the number of paid tolls or toll revenue.

The series starts on launch day. One historical comparison is available for the first five weekdays. The MTA published an adjusted January weekday benchmark of 583,000 CBD entries based on 2022–2024 observations. The later open-data extract averages 535,326.8 on January 6–10, including excluded roads, or **8.18% below that benchmark**. The [MTA’s original week-one slides](https://www.mta.info/document/162396#page=7) report a 7.51% decline using the figures then available. The project recalculates the percentage with the later observations and the same published benchmark. Neither percentage describes the full February–May period.

**Evidence** · [Mileage models and index](results/vmt.csv) · [Daily detector counts](results/roadway_daily.csv) · [Five-weekday comparison](results/roadway_benchmark.csv) · [MTA mileage data](https://data.ny.gov/d/jbxx-kxff)

## 3. The mix of taxi and for-hire trips changed

The MTA’s published *Entering CBD* series shows a net increase of **862 passenger trips per day** across four services. Yellow taxis gained about 2,695 trips per day while high-volume for-hire vehicles (FHVs) lost about 2,265. Traditional FHVs recorded the fastest growth, 72.72%, from a base of about 602 daily trips. That translated into about 438 additional trips per day.

![Daily trip changes in the MTA series were about plus 2,695 Yellow, minus 2,265 high-volume FHV, plus 438 traditional FHV and minus 5 Green.](figures/03-taxi-services.png)

### Why the combined result changes sign

The reconstruction uses individual records from the NYC Taxi and Limousine Commission (TLC). It counts a trip when the pickup zone is outside the MTA’s designated set and the drop-off zone is inside. The drop-off date approximates arrival. The endpoints reveal neither the route nor the moment of a boundary crossing.

| Service | MTA trips/day, 2024 | MTA trips/day, 2025 | MTA change | Cleaned TLC change on the same dates |
|---|---:|---:|---:|---:|
| Yellow taxi | 16,676 | 19,370 | +16.16% | +8.90% |
| High-volume FHV | 55,430 | 53,165 | −4.09% | −4.07% |
| Traditional FHV | 602 | 1,039 | +72.72% | +73.00% |
| Green taxi | 156 | 151 | −3.17% | −2.80% |
| **All four services** | **72,863** | **73,725** | **+1.18%** | **−0.51%** |

Holding the calendar fixed narrows the explanation. For Yellow taxis, the MTA series exceeded the cleaned reconstruction by about **366 trips per day in 2024** and **1,608 in 2025**. That widening gap of about 1,242 trips per day accounts for almost all of the 1,233-trip difference in overall daily growth, with small offsetting differences elsewhere. The comparison locates the discrepancy. It cannot identify exactly which processing decisions produced it.

Coverage also varies by service. Across the 15 months of source files per service from 2023 through 2025, the cleaning process retained only **19.57%** of traditional FHV records. About 18.0 million of 22.5 million original records failed checks for usable zone IDs. The Yellow retention rate for January–May fell from 96.67% in 2024 to 91.83% in 2025. These checks concern all source records, well before selection of inbound trips. They do not supply a correction factor for the inbound results.

### Does the mix of weekdays matter?

Taking 16 complete Monday–Sunday weeks per year gives each weekday equal weight. The February 5–May 26, 2024 and February 3–May 25, 2025 samples average 72,772 and 72,079 daily TLC trips. The **−0.95%** difference has a descriptive 95% interval from **−2.68% to +0.69%**, obtained by resampling 16 pairs of weeks 10,000 times. The interval includes zero. A separate model adjusting for weekday, month and federal holidays gives **−0.79%** with a 95% interval from **−2.99% to +1.47%**. Weather was unavailable.

Service-level directions are consistent across sources. The small pooled change is sensitive to which records are counted. For that reason, this study uses the MTA series for the published service totals and the TLC sample to examine variation by trip origin and day.

**Evidence** · [Official series](results/taxi_official.csv) · [Same-date TLC reconstruction](results/taxi_calendar.csv) · [Record retention](results/taxi_cleaning.csv) · [Balanced weeks and adjusted estimates](results/taxi_balanced.csv) · [MTA trip definitions](https://data.ny.gov/d/d3qp-nhf8)

## 4. Origin areas tell different stories in percentages and counts

The project assigns an **origin-area income proxy** to a taxi pickup zone or a subway boarding complex. It holds the 2019–2023 American Community Survey (ACS) estimates fixed across both travel years. A person boarding a train near work and one boarding near home may share the same station classification. The data do not reveal either person’s household income or residence.

The primary classification compares local income estimates with citywide household thresholds of approximately $33,877, $80,007 and $155,886 in 2023 dollars. Q1 is the lowest band and Q4 the highest. The cutoff rule does not divide trips or stations into four equally sized groups.

![Under the main income definition, Q1 had the fastest subway growth at 13.39%. Q3 added the most daily trips at 22,593.](figures/04-income-origins.png)

**The answer depends on the question.** Under this definition, Q1 had the fastest estimated subway growth at 13.39%, or about 6,126 additional trips a day. Q3 grew 8.82% from a much larger starting volume, adding about 22,593 trips per day. The latter figure is more informative about the amount of additional travel.

| Origin band | TLC trips/day in 2024 | TLC change | Subway trips/day in 2024 | Subway change |
|---|---:|---:|---:|---:|
| Q1 · Lower | 818 | +7.02% | 45,748 | +13.39% |
| Q2 · Lower middle | 13,829 | −0.57% | 296,770 | +5.95% |
| Q3 · Upper middle | 23,360 | −0.94% | 256,046 | +8.82% |
| Q4 · Higher | 21,223 | −1.07% | 155,800 | +7.16% |

The Q1 taxi result amounts to about 57 extra trips a day. This part of the analysis drops February 29, 2024 to match 120 calendar dates in each year, producing a **−0.49%** change for all TLC origins combined. The subway estimates retain all calendar days. Special and unclassified origins remain in the totals. They accounted for about 18.26% of TLC trips and 4.67% of subway trips in 2024. The four rows above exclude them.

**The ranking is sensitive to how areas are grouped.** When the cutoffs come from the distribution of tract median incomes, with or without household weights, Q1 falls from first to fourth in subway percentage growth. In contrast, substituting an 800-meter area around each station or excluding origins with large margins of error leaves the main subway ordering intact. The evidence supports variation by origin area. It does not establish which households benefited most.

### Fair Fares measures a different part of a trip

Paid Fair Fares entries at the 65 CBD complexes rose from 30,506 to 33,537 per day (**+9.93%**). Their share of all paid entries rose from 2.22% to 2.28%, a change of about **0.05 percentage points** using unrounded shares. The matched comparison group rose 2.47% in volume while its share fell about 0.03 percentage points.

These are journeys **starting** at those stations. Five distinct Manhattan comparison complexes outside the CBD fill 65 matching slots through repeated use. Heavy reuse, possible spillovers and the transition between MetroCard and OMNY limit interpretation. The series describes fare-program use and cannot identify enrollment or all travel by lower-income households.

**Evidence** · [Origin groups and special categories](results/income.csv) · [Alternative classifications](results/income_sensitivity.csv) · [Paid entries by fare category](results/fair_fares.csv) · [Census household distribution](https://api.census.gov/data/2023/acs/acs5/groups/B19001.html)

## 5. Could the toll explain these changes?

A credible causal comparison would need to show how the district would have evolved in the absence of tolling. The study tested one possible comparison using daily passenger-trip drop-offs in the 38 designated taxi zones and selected zones farther north. This measure includes trips that also began inside the district, so it answers a different question from the inbound counts.

The models account for stable differences between zones and for conditions common to all zones on each date. The study repeats the comparison for **2023 versus 2024**, before tolling began. If the selected areas already moved differently, the comparison group offers a weak guide to what would have happened in 2025.

![Drop-off comparisons across three northern zone sets. Traditional FHV estimates range from minus 1.3% to plus 12.7%. Several earlier placebo intervals exclude zero.](figures/05-zone-comparisons.png)

Two findings weaken causal attribution. First, the traditional FHV estimate changes from **−1.26%** with five nonadjacent northern comparison zones to **+12.75%** with five boundary zones and **+3.40%** with eleven northern zones. Second, **nine of twelve** pre-policy intervals exclude zero. The tests share zones and use no adjustment for multiple comparisons. This count highlights the persistence of earlier differences, without treating the tests as independent evidence. Traffic can also shift into nearby comparison areas.

**Evidence** · [Model estimates and pre-policy diagnostics](results/taxi_zone_sensitivity.csv) · [Methods and limits](METHODS.md)

## Conclusion

The strongest finding concerns the direction of change. In February–May 2025, both mileage models placed driving inside the toll zone below levels from the same months of 2024, and estimated inbound subway trips rose in every matched month. Taxi and for-hire services moved in different directions. The apparent leader in subway percentage growth by origin-area income changed when the classification changed.

These results document how travel patterns differed during the early months of tolling. Establishing how much the toll contributed would require a more convincing comparison over a longer period. Establishing who gained or lost would also require evidence on individual travel choices, toll payments and exemptions, time savings and access to destinations.

[Source catalog](DATA_SOURCES.md) · [Methods and limits](METHODS.md) · [Data dictionary](DATA_DICTIONARY.md) · [Reproduction guide](REPRODUCIBILITY.md)
