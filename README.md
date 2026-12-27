# NYC Congestion Pricing Analysis

**What changed in the first four full months of Manhattan’s congestion toll?** Comparing February–May 2025 with the same months in 2024, estimated inbound subway travel grew by **59,785 trips per day**. Both MTA models showed less driving inside the toll zone. The mix of taxi and for-hire trips shifted, and the combined direction depended on the data source.

[**Read the research report**](REPORT.md) · [Browse the evidence](DATA_DICTIONARY.md) · [Check the sources](DATA_SOURCES.md) · [Reproduce the analysis](REPRODUCIBILITY.md)

![Estimated inbound subway trips per day increased from 651,791 in February–May 2022 to 851,141 in February–May 2025.](figures/01-subway.png)

For a single file you can read offline, download [the HTML report](REPORT.html) and open it in a browser. It includes the charts, references and downloadable CSV tables.

## Findings at a glance

| Question | What the evidence shows |
|---|---|
| Did travel by subway into the district rise? | **+7.55%** in estimated trips to the 65 designated CBD station complexes from outside that set. All four months rose. Growth also preceded tolling. |
| Did driving fall? | Inside the Congestion Relief Zone, modeled miles per day fell **3.68%** using aggregated GPS and **13.43%** using connected vehicle data. Detector counts have a separate five-weekday benchmark. |
| What changed for taxi and for-hire services? | Yellow and traditional for-hire trips rose. Green and high-volume trips fell. On the same dates, total daily trips rose **1.18%** in the MTA series and fell **0.51%** in the cleaned TLC sample. |
| Did lower-income origins see larger gains? | The lowest band had the highest subway percentage increase under the primary income definition. It ranked fourth under two alternative cutoffs. Neighborhood classifications cannot identify passenger income. |

The analysis describes an early period after the January 5, 2025 launch. It cannot determine the policy’s causal effect, track individual travelers between modes or establish how toll costs and benefits were distributed.

## Explore the project

- [Report](REPORT.md) covers the findings, five charts, conflicting estimates and conclusion.
- [Methods and limits](METHODS.md) explains how dates, geography, coverage and uncertainty affect the results.
- [Source catalog](DATA_SOURCES.md) links to the agency data, definitions and publication used for the historical comparison.
- [Data dictionary](DATA_DICTIONARY.md) explains the fields and original inputs for all [14 aggregate tables](results/).
- [Reproduction guide](REPRODUCIBILITY.md) describes the seven [analysis notebooks](notebooks/), their run order and the data access needed for a fresh rebuild.

## Verify the published numbers

From this directory, run the following with Python 3.11. The check uses the standard library and the files in this repository. No account, API key or raw trip download is needed.

```sh
python3 scripts/verify_release.py
```

The check validates the release files and recomputes key comparisons from the aggregate tables. It does not fetch fresh data or refit the models. The publication figures can be redrawn from those tables with [the figure script](scripts/build_figures.py).

## Citation and reuse

NYC Congestion Pricing Analysis Sources. *Travel in Manhattan after congestion pricing began*. Version 1.0.0. Cite the specific version or commit used, along with the underlying agencies for any data you use. See [citation metadata](CITATION.cff) and [reuse information](NOTICE.md). This is an independent analysis.
