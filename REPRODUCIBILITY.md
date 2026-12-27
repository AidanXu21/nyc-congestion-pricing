# Checking and rebuilding the analysis

To check the published evidence, use the files in this release. To run the analysis again from agency data, use a **separate working copy**. A new download can include revisions to historical records. The [source register](DATA_SOURCES.md) identifies the datasets, coverage and snapshot dates.

## Check the release without downloading data

Open a terminal at the repository root, where `README.md` sits. Use Python 3.11 for the following command. It uses only the standard library.

```sh
python3 scripts/verify_release.py
```

The release check operates on the files shipped here. It cannot certify the original data collection or rerun the statistical models. The [results directory](results/) contains compact CSV files for independent checks. For example, the [daily roadway table](results/roadway_daily.csv) gives a way to calculate the first-week comparison with only Python.

```python
import csv
from pathlib import Path
from statistics import mean

with Path("results/roadway_daily.csv").open(newline="") as stream:
    days = [r for r in csv.DictReader(stream) if "2025-01-06" <= r["date"] <= "2025-01-10"]
assert len(days) == 5
observed = mean(int(r["cbd_entries"]) for r in days)
print(f"{observed:,.1f} entries per day, {100 * (observed / 583000 - 1):+.2f}%")
```

Expected output is **535,326.8 entries per day, −8.18%**. The numerator includes excluded roadways. The [historical benchmark](inputs/mta_cbd_historical_entry_baseline.csv) is the January weekday estimate in the MTA's [Week One Update, slide 7](https://www.mta.info/document/162396#page=7).

## Rebuild from agency data

### 1. Prepare a separate working copy

The study environment used Python 3.11.2. [Requirements](requirements.txt) pin the observed versions of direct dependencies and key runtime backends. They leave some indirect dependencies to the package installer. The original working data occupied roughly 18 GiB, including some legacy products. Allow extra space for downloads, intermediate tables, temporary files and the environment. Notebook 04 sets a 4 GB limit for DuckDB. Other processes and the Python kernel also use memory.

From the root of the working copy on macOS or Linux, run the following commands.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python scripts/setup_workdirs.py
python -m jupyterlab
```

On Windows, use `py -3.11 -m venv .venv` followed by `.venv\Scripts\Activate.ps1` in PowerShell. Then run the same commands beginning with `python -m pip install`.

[Setup](scripts/setup_workdirs.py) creates the local data and output directories. It copies the supplied benchmark to `data/external/mta_cbd_historical_entry_baseline.csv` and leaves an existing, different copy untouched. The public input preserves the source, value and review dates. Distinct role labels replace the names in the original transcription record. These labels do not document a new review. If the input is missing when Notebook 05 reaches Cell 5A, that cell creates an incomplete template and stops. Use the supplied input in a fresh working copy or independently transcribe and check the benchmark. Keep any identifiable review records private.

### 2. Set up data access

- A fresh run needs network access to the publishers listed in [Data sources](DATA_SOURCES.md). New York State Open Data requests in Notebooks 05 and 06 can use an optional `SOCRATA_APP_TOKEN` supplied to the environment before Jupyter starts.
- For a fresh Census download, obtain a [Census API key](https://api.census.gov/data/key_signup.html). Notebook 07 accepts `CENSUS_API_KEY` from the environment or prompts for it with hidden input. Keep credentials out of notebook cells, checked-in files and screenshots.
- Keep the same location throughout a run. Several local manifests record absolute paths, timestamps and source identities. Moving an existing cache can invalidate its checks. Keep cached data and its metadata together.

### 3. Run each notebook in order

Open the files from `notebooks/` in JupyterLab. Use a fresh kernel for each file and run its cells from the top, including the final validation and additional analysis cells. Keep the same kernel within a notebook. Stop at a failed check and review the source or cached file it identifies before continuing.

| Notebook | What to expect and what to check |
|---|---|
| [01 · Downloads](notebooks/01_download_data.ipynb) | Retrieves four TLC services for January–May in 2023, 2024 and 2025. Confirm 60 files in `data/raw/tlc/download_manifest.csv`. The last cell fetches four geography inputs and writes `data/external/static_source_manifest.csv`. |
| [02 · Cleaning](notebooks/02_clean_taxi_data.ipynb) | Reads the manifest and zone lookup, resolves service schemas, tests the cleaner on a real Green partition, then writes and verifies all 60 partitions. Check `data/processed/tlc_cleaning_audit.csv` for successful verification across every service and month. |
| [03 · Geography](notebooks/03_define_crz_zones.ipynb) | Reads the static sources from 01. Check the lookup of 265 IDs, the 38 official CBD zone IDs and the classified polygons. The map appears in the notebook. The saved crosswalk and geometry are under `data/processed/geography/`. |
| [04 · Taxis and for-hire vehicles](notebooks/04_taxi_analysis.ipynb) | Uses 02 and 03 plus a separate MTA monthly download. Check `data/processed/taxi_analysis/analysis_success_receipt.json`. Continue through the descriptive, adjusted and comparison-zone analyses. The latter produce `final/tlc_zone_panel_analysis_receipt.json` within the same folder. Successful computation does not establish parallel trends. |
| [05 · Roadways](notebooks/05_mta_crz_entries.ipynb) | This branch can run independently after setup. It downloads vehicle counts and mileage, audits 147 daily records, reads the staged benchmark and writes `data/processed/mta_crz_entries/`. Check that each day's combined entries equal CRZ plus excluded-roadway entries. |
| [06 · Subway and regional transit](notebooks/06_subway_analysis.ipynb) | This branch can also run independently. Verify the 65 CBD station complexes and January–May coverage for 2022–2025 in the OD analysis. Complete added cells A–D for paid entries, Fair Fares and regional context. Outputs go to `data/processed/subway/` and `data/processed/transit/`. |
| [07 · Origin-area income](notebooks/07_equity_analysis.ipynb) | Requires the geography, detailed trip and subway outputs from 03, 04 and 06. It retrieves ACS and TIGER data, builds the origin crosswalks, and compares trip patterns. Run added cells A–C for Fair Fares, classification sensitivity and interpretation. Inspect the success records in `data/processed/equity/`. |

The last cell of 07 audits its generated interpretation. To check additional text, set `DRAFT_INTERPRETATION_TEXTS_CC` to a string or a dictionary of named drafts in the same kernel before running that cell. The language check uses rules and cannot establish that a report's numerical claims or interpretations are correct.

### 4. Compare new results with the release

After all seven notebooks finish, export aggregates to a **new directory** from the working copy's root. The explicit output path keeps the original CSVs in `results/` intact.

```sh
python scripts/export_results.py . --output outputs/rebuilt-results
```

[The exporter](scripts/export_results.py) reads validated project products and selects public columns. It checks expected table sizes. Compare the rebuilt CSVs with their namesakes under `results/`. Start with time windows, coverage and units, then examine differences in levels and changes. The notebooks write their analytical charts to `outputs/figures/`. The report uses a separate set of figures drawn directly from the distributed CSVs. To regenerate those figures without running any notebooks, install the listed dependencies, then run the following command **in a disposable copy**.

```sh
python scripts/build_figures.py
```

[The plotting script](scripts/build_figures.py) reads `results/` and writes to `figures/`, replacing matching images in that copy. Image bytes can differ by platform, plotting environment or font, so run the release check on an untouched copy. When inspecting newly downloaded data, first compare `outputs/rebuilt-results/` with `results/`. Review figure titles and annotations against any changed numbers before reusing them.

### 5. Rebuild the reader edition

Run `python scripts/build_report.py outputs/report.html` with the listed dependencies to create a self-contained HTML document. It uses the Markdown report, its companion documents, figures, result tables and the anonymized benchmark. The distributed copy is named `REPORT.html`. A reader can open that file in a browser without a running server. The original source notebooks and code remain in the repository.

## File integrity

[Release checksums](SHA256SUMS) cover the files distributed with this release, except for the checksum list itself. [Source checksums](SOURCE_SHA256SUMS) identify 85 files in the separate research environment, including 60 monthly TLC inputs, 15 MTA extracts, four geography files, five ACS county responses and one TIGER archive. Each entry gives the SHA-256 digest and a path relative to the original analysis root. The raw files do not ship with this repository. The source list deliberately omits local logs, credentials, metadata sidecars and the original reviewer record.

On a Mac with an existing full working copy, run `shasum -a 256 -c SOURCE_SHA256SUMS` from the root containing those files and the source list. Use `sha256sum -c SOURCE_SHA256SUMS` on Linux. Even with the same query, publishers can revise records, and a software change can alter Parquet bytes. A different digest warrants comparing the source version and numerical results. The fast release check never requires the 85 private working files.

### Preparing an intentional revision

Keep the distributed snapshot unchanged for comparison. In a new working copy, review every change to the results and the report. Regenerate the charts if the data change. Rebuild the reader with `python scripts/build_report.py REPORT.html` after edits to the report or its companion documents. Preview changed files with `python3 scripts/update_checksums.py`. After reviewing the list, use `python3 scripts/update_checksums.py --write` followed by `python3 scripts/verify_release.py`. The updater only revises paths already in the manifest. It never adds new files. Review new files separately, including their permissions and provenance. The validator includes checks specific to this study period and snapshot. Investigate differences before revising those checks.

## Handling cache or source changes

- **01** reuses valid TLC downloads. `FORCE_REFRESH_STATIC` controls replacement of static geographic inputs.
- **04** initially downloads a missing MTA snapshot. The public copy defaults to `REFRESH_MTA_CACHE = False` to protect an existing snapshot. `VERIFY_MTA_REMOTE_VERSION = True` checks the publisher's current version. Set the refresh flag to true only for an intentional update. Disable the remote check only for an offline replay with a complete cache.
- **05** validates source versions, query definitions and local metadata. Preserve any mismatched cache for diagnosis, then rebuild that branch in a clean location.
- **06** has separate controls for `REFRESH_SUBWAY_STATION_SNAPSHOT`, `REFRESH_SUBWAY_INBOUND_OD_CACHES`, `REFRESH_SUBWAY_PAID_ENTRY_CACHES`, `REFRESH_FAIR_FARES_CACHES` and `REFRESH_REGIONAL_TRANSIT_CACHE`. Changing the station list requires checking all downstream station classifications.
- **07** reuses the Census snapshot unless `REFRESH_ACS_2023_SNAPSHOT` is enabled. If geography, detailed trip records or station inputs change, rebuild the affected downstream products together.

## Scope of verification

The release contains source-only notebooks with saved outputs, execution counters and local metadata cleared. The public copies also change the cache default in 04, clarify reviewer privacy in 05 and suppress potentially sensitive Census request details in 07. The calculation rules are unchanged.

All seven notebooks passed format checks and Python compilation. The observed environment matched the listed versions. An isolated replay of Notebook 05 Cell 5A with the saved daily totals and redacted input reproduced the historical comparison. The full pipeline was not re-executed against fresh downloads for this release. The raw snapshots and detailed trip records remain outside the repository. Availability, schema changes, publisher revisions and package differences can affect a future rebuild.
