# NYC Congestion Pricing Analysis Sources

This study compares travel around the [January 5, 2025 launch of congestion pricing](https://www.mta.info/document/165006#page=76). The principal comparison covers February through May 2024 and the same months in 2025. January 2025 includes four days before the launch. Earlier years provide context where available.

The links below lead to the original publishers. The dates in **Snapshot history** record when the inputs were obtained or checked. [Source checksums](SOURCE_SHA256SUMS) identify the exact files. A new download may reflect revisions. The report's calculations, selection rules and interpretations are the project's own.

## Roadway entries and distance traveled

The Metropolitan Transportation Authority (MTA) publishes both series through New York State Open Data. [Notebook 05](notebooks/05_mta_crz_entries.ipynb) keeps the Congestion Relief Zone (CRZ) and excluded roadways separate, combining them only when the comparison calls for total central business district (CBD) entries.

| Primary source | Coverage and use |
|---|---|
| [MTA Congestion Relief Zone Vehicle Entries · t6yz-b64h](https://data.ny.gov/d/t6yz-b64h) | January 5 to May 31, 2025. The project sums crossing events by local hour, approach and vehicle class. Repeated crossings count separately. The feed starts at launch and cannot establish a pre-launch trend or identify toll payments. |
| [MTA, *Congestion Relief Zone Tolling Week One Update*, slides 6–7](https://www.mta.info/document/162396#page=7) | January 13, 2025. Slide 7 gives a **583,000** weekday benchmark adjusted for January from 2022–2024 observations. The project uses the January row and includes excluded-roadway entries in the observed total for Monday, January 6 through Friday, January 10. |
| [MTA Vehicle Miles Traveled in the Central Business District · jbxx-kxff](https://data.ny.gov/d/jbxx-kxff) | January 2024 through May 2025. Each month has two areas. Average daily miles come from separate aggregated GPS (AGPS) and connected vehicle data (CVD) models. The project weights each month's daily level by its calendar days. |

**Why the first-week percentages differ.** The MTA slide shows −7.51% using the figures available that week. The later open-data extract contains 2,676,634 combined entries over the five weekdays. Dividing by five gives 535,326.8 per day. Relative to the same 583,000 benchmark, that gives **−8.18%**. This is a calculation from the later extract. It describes only those five weekdays.

**Why the mileage summaries differ.** The two CRZ models give changes of −3.68% and −13.43%. Their simple mean is −8.55%. The publisher also indexes each model to January 2024 before averaging the two indices. The resulting index changes by −8.42%. Index points and miles have different units.

## Taxis, for-hire vehicles and zone boundaries

[Notebook 01](notebooks/01_download_data.ipynb) retrieves the files. [Notebook 02](notebooks/02_clean_taxi_data.ipynb) checks and cleans each service and month. [Notebook 03](notebooks/03_define_crz_zones.ipynb) assigns zone membership. [Notebook 04](notebooks/04_taxi_analysis.ipynb) compares the two trip series below.

| Primary source | Coverage and use |
|---|---|
| [NYC Taxi and Limousine Commission (TLC) trip records and data dictionaries](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | January–May in 2023, 2024 and 2025. Fifteen monthly Parquet files for each of Yellow, Green, traditional for-hire vehicle (FHV) and high-volume FHV services. The project uses recorded pickup and drop-off zones and assigns arrival time from drop-off. Missing locations particularly affect traditional FHV coverage. |
| [TLC taxi zone lookup](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) and [taxi zone polygons](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip) | The lookup provides zone identifiers, names and boroughs. The polygons support mapping and allocation of Census data to pickup areas. |
| [MTA Central Business District Taxi Zones · yfdc-w5jh](https://data.ny.gov/d/yfdc-w5jh) | Membership in this set of 38 official zone IDs determines whether a trip endpoint is inside. An inbound trip begins outside the set and ends inside it. |
| [MTA Central Business District Geofence · srxy-5nxn](https://data.ny.gov/d/srxy-5nxn) | Seven polygon features provide a boundary reference for geographic checks. Taxi-zone membership follows the official ID list above. |
| [MTA Central Business District Taxi and For-Hire Vehicle Trips · d3qp-nhf8](https://data.ny.gov/d/d3qp-nhf8) | Published monthly trip totals by service, relationship to the CBD, day type and time period. The main service comparison pools **Entering CBD** trips over February–May and divides by 121 calendar days in 2024 and 120 in 2025. |

The official monthly totals and cleaned TLC endpoint sample differ in coverage. The report compares both on identical dates before examining alternative windows. The project's balanced TLC comparison uses 16 full weeks in each year. A separate origin-area comparison uses 120 dates per year, dropping February 29, 2024. None of these trip records reveals a vehicle's complete route.

## Subway and regional travel

[Notebook 06](notebooks/06_subway_analysis.ipynb) uses different sources for inferred destinations, paid entries and regional ridership. Only the origin–destination (OD) estimates support a directional subway comparison.

| MTA primary source | Coverage and use |
|---|---|
| [Subway Stations and Complexes · 5f5g-n3cz](https://data.ny.gov/d/5f5g-n3cz) | The project fixes the official CBD flag and complex IDs across years. The resulting destination set contains 65 complexes. Coordinates and boroughs describe boarding locations. |
| Subway Origin-Destination Ridership Estimate, [2022 · nqnz-e9z9](https://data.ny.gov/d/nqnz-e9z9), [2023 · uhf3-t34z](https://data.ny.gov/d/uhf3-t34z), [2024 · jsu2-fbtj](https://data.ny.gov/d/jsu2-fbtj) and [2025 · y2qv-fytt](https://data.ny.gov/d/y2qv-fytt) | January–May each year. The query selects trips from outside the CBD set to a destination inside it. Each average for a weekday and departure hour is multiplied by the number of occurrences of that weekday in the month. Destinations are estimated and the source supplies no sampling variance for these cells. |
| Subway Hourly Ridership, [2020–2024 · wujg-7c2s](https://data.ny.gov/d/wujg-7c2s) and [beginning 2025 · 5wq4-mkjj](https://data.ny.gov/d/5wq4-mkjj) | January–May 2023–2025. OMNY and MetroCard entries identify where subway trips begin. The transfer field is already included in ridership. Payment and fare categories support the Fair Fares comparison. |
| [Regional Transit Ridership · sv2g-g4mz](https://data.ny.gov/d/sv2g-g4mz) | January–May 2023–2025. Monthly totals cover 12 operator and mode combinations. The data do not identify trip direction, CBD destinations or individual bus routes. |

**Fair Fares.** The analysis combines the MetroCard and OMNY Fair Fare categories where present. The comparison matches 65 CBD complexes to five distinct non-CBD Manhattan complexes, with reuse, based on location and February–May 2024 volume. It measures use of a fare category at those stations. Riders may make multiple trips and use different payment systems. The counts cannot identify enrollment or all lower-income riders.

## Origin-area income and geography

[Notebook 07](notebooks/07_equity_analysis.ipynb) joins the pickup areas and boarding complexes to the U.S. Census Bureau's [2019–2023 American Community Survey five-year detailed tables](https://api.census.gov/data/2023/acs/acs5.html). All years use the same geography and income reference period.

| Census Bureau source | Fields and purpose |
|---|---|
| [B19001 · Household income distribution](https://api.census.gov/data/2023/acs/acs5/groups/B19001.html) | `B19001_001E` through `B19001_017E`. The project interpolates within citywide household income bands to set cutoffs of $33,876.67, $80,006.78 and $155,886.35 in 2023 dollars. |
| [B19013 · Median household income](https://api.census.gov/data/2023/acs/acs5/groups/B19013.html) | `B19013_001E` and `B19013_001M` provide the tract median and its margin of error. The project flags a margin at least half the estimate for a sensitivity check. |
| [B11001 · Household type](https://api.census.gov/data/2023/acs/acs5/groups/B11001.html) | `B11001_001E` supplies the household count for geographic weighting and checks. |
| [2023 TIGER/Line tract files](https://www2.census.gov/geo/tiger/TIGER2023/TRACT/) · [New York ZIP](https://www2.census.gov/geo/tiger/TIGER2023/TRACT/tl_2023_36_tract.zip) | The project matches 2,327 tracts by geographic ID in state 36 and counties 005, 047, 061, 081 and 085, covering all five boroughs. |

The taxi analysis allocates tract income distributions to overlapping zones by area, assuming households are spread uniformly within tract land. The subway analysis uses the tract at the boarding complex and checks an alternative 800-meter radius. The groups describe trip origins. An individual rider's income and home address remain unknown.

## Snapshot history

These are UTC dates recorded in the project's source manifests and retrieval metadata. They identify when the project obtained or checked a file, independently of the dates the observations describe.

| Recorded date | Source activity |
|---|---|
| September 9, 2026 | The project checked 60 cached TLC files and downloaded the four geographic inputs. The original download dates of the cached TLC files are unknown. |
| November 14–16, 2026 | Vehicle entries retrieved on November 14, historical benchmark transcribed and checked on November 15, mileage retrieved on November 16. |
| November 19–21, 2026 | Station list and four OD years retrieved on November 19, hourly entry extracts on November 20, fare-category extracts and regional transit on November 21. |
| November 22, 2026 | Census tract attributes and boundaries retrieved. |
| November 25, 2026 | MTA monthly Taxi/FHV aggregate retrieved. |

When citing a result, name the agency and dataset, the study window and the unit. Credit the project for calculations based on those sources. Consult the linked publishers for their current terms and documentation. This repository does not grant rights to third-party source material.
