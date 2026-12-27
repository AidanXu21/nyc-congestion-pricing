"""Check the packaged analysis without network access or external dependencies."""
import ast
import base64
from html.parser import HTMLParser
import calendar
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "SHA256SUMS"
EXPECTED = {
    "roadway_daily":147, "roadway_benchmark":1, "vmt":36,
    "taxi_official":5, "taxi_calendar":5, "taxi_balanced":5,
    "taxi_zone_sensitivity":12, "taxi_cleaning":60, "subway_monthly":20,
    "subway_comparisons":3, "income":13, "income_sensitivity":13,
    "fair_fares":24, "regional_transit":12,
}

def check(ok, message):
    if not ok:
        raise ValueError(message)

def approx(actual, expected, name, tol=1e-6):
    check(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=tol),
          f"{name}: got {actual}, expected {expected}")

def file_checks():
    entries = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ",1)
        p = ROOT / filename
        check(p.resolve().is_relative_to(ROOT) and not p.is_symlink(), filename)
        check(filename not in entries and p.is_file(), f"Missing or duplicate {filename}")
        check(hashlib.sha256(p.read_bytes()).hexdigest() == digest, f"Changed file: {filename}")
        entries[filename] = p
    for folder,ext,n in (("notebooks","ipynb",7),("figures","png",5),("results","csv",14)):
        found = {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).glob("*."+ext)}
        check(len(found)==n and found<=set(entries), f"Review {folder}")
    for name in ("README.md","METHODS.md","REPORT.md","DATA_DICTIONARY.md","DATA_SOURCES.md",
                 "REPRODUCIBILITY.md","NOTICE.md","CITATION.cff","requirements.txt",
                 "inputs/mta_cbd_historical_entry_baseline.csv","scripts/verify_release.py"):
        check(name in entries, f"Missing manifest entry: {name}")
    # Basic local path and credential patterns. Manual review is still necessary.
    private = re.compile(r"(?i)/(?:Users|home)/[^/\s]+/|[A-Z]:\\{1,2}Users\\{1,2}|"
                         r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|"
                         r"(?:github_pat_|gh[pousr]_)[A-Za-z0-9_]{26,}|"
                         r"(?i:[?&](?:key|api_key|app_token|access_token)=)[A-Za-z0-9_-]{15,}")
    for name,p in entries.items():
        if p.suffix==".png":
            check(p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), f"Bad PNG: {name}")
            continue
        body = p.read_text(encoding="utf-8")
        check(not private.search(body),f"Review private path or credential pattern in {name}")
        if p.suffix==".md":
            for link in re.findall(r"\]\(([^)\s]+)\)",body):
                if link.startswith(("https://","http://","#")):
                    continue
                target = (p.parent/unquote(link.split("#")[0])).resolve()
                check(target.is_relative_to(ROOT) and target.exists(), f"{name}: missing link {link}")
                if target.is_file() and target != MANIFEST:
                    check(target.relative_to(ROOT).as_posix() in entries, f"Unlisted target {link}")
        if p.suffix==".py":
            ast.parse(body,filename=name)
    cell_counts=[]
    for path in sorted((ROOT/"notebooks").glob("*.ipynb")):
        nb=json.loads(path.read_text(encoding="utf-8"))
        check(nb["nbformat"]==4, path.name)
        cell_counts.append(len(nb["cells"]))
        for i,cell in enumerate(nb["cells"],1):
            check(not cell.get("attachments") and not cell.get("outputs") and
                  cell.get("execution_count") is None, f"Uncleared {path.name} cell {i}")
            if cell["cell_type"]=="code":
                compile("".join(cell["source"]), f"{path.name}:{i}", "exec")
    check(cell_counts==[7,8,8,23,11,13,9], f"Notebook cell counts {cell_counts}")
    print(f"OK  {len(entries)} file checksums, relative links, 7 notebooks / 79 cells, 5 figures")

class ReaderCheck(HTMLParser):
    """Compare the embedded downloads and charts to the public files."""
    def __init__(self):
        super().__init__()
        self.ids, self.targets, self.csvs, self.plots = set(), set(), set(), set()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            check(attr["id"] not in self.ids, "Duplicate HTML anchor")
            self.ids.add(attr["id"])
        if tag == "img":
            check(attr.get("alt") and attr["src"].startswith("data:image/png;base64,"), "Chart or alt text")
            raw = base64.b64decode(attr["src"].split(",",1)[1],validate=True)
            self.plots.add(hashlib.sha256(raw).hexdigest())
        if tag == "a":
            href = attr["href"]
            if "download" in attr:
                name = attr["download"]
                check(Path(name).name == name and name.endswith(".csv"), "Invalid download")
                path = ROOT / ("inputs" if name.startswith("mta_cbd_") else "results") / name
                check(href.startswith("data:text/csv;base64,"), "CSV download type")
                check(base64.b64decode(href.split(",",1)[1],validate=True)==path.read_bytes(), name)
                self.csvs.add(name)
            elif href.startswith("#"):
                self.targets.add(href[1:])
            else:
                check(href.startswith("https://"), "Unresolved reader link")

def reader_check():
    reader=ReaderCheck()
    reader.feed((ROOT/"REPORT.html").read_text(encoding="utf-8"))
    reader.close()
    check(reader.targets<=reader.ids, "Broken internal report anchor")
    check(reader.csvs=={p.name for folder in ("inputs","results") for p in (ROOT/folder).glob("*.csv")}, "Report download coverage")
    check(reader.plots=={hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/"figures").glob("*.png")}, "Embedded figures differ")
    print("OK  Standalone report links, 5 embedded charts and 15 unique CSV downloads")

def read_tables():
    tables={}
    for key,n in EXPECTED.items():
        with (ROOT/"results"/(key+".csv")).open(encoding="utf-8",newline="") as fh:
            data=list(csv.DictReader(fh))
        check(len(data)==n, f"{key}: expected {n} rows")
        for r in data:
            check(None not in r and None not in r.values(),f"Ragged row in {key}")
            if "change_pct" in r and r["change_pct"] and "pre_daily" in r:
                approx(r["change_pct"],100*(float(r["post_daily"])/float(r["pre_daily"])-1),key)
            for side in ("pre","post"):
                if f"{side}_total" in r:
                    approx(r[f"{side}_daily"],float(r[f"{side}_total"])/int(r[f"{side}_days"]),key)
        tables[key]=data
    print(f"OK  {len(tables)} tables / {sum(EXPECTED.values())} rows, rate and percentage arithmetic")
    return tables

def road(t):
    daily=t["roadway_daily"]
    for i,r in enumerate(daily):
        check(r["date"]==str(dt.date(2025,1,5)+dt.timedelta(days=i)), "Unexpected date")
        approx(int(r["crz_entries"])+int(r["excluded_roadway_entries"]),r["cbd_entries"],r["date"])
    for k,n in zip(("crz_entries","excluded_roadway_entries","cbd_entries"),(72345641,9610677,81956318)):
        approx(sum(int(r[k]) for r in daily),n,k)
    b=t["roadway_benchmark"][0]
    with (ROOT/"inputs/mta_cbd_historical_entry_baseline.csv").open(encoding="utf-8",newline="") as f:
        original=next(csv.DictReader(f))
    approx(original["historical_avg_daily_cbd_entries"],b["baseline_daily"],"January benchmark")
    check((b["start"],b["end"],b["days"])==("2025-01-06","2025-01-10","5"),"Benchmark period")
    observed=sum(int(r["cbd_entries"]) for r in daily if b["start"]<=r["date"]<=b["end"])/5
    approx(observed,b["observed_daily"],"January observed")
    approx(b["change_pct"],100*(observed/583000-1),"January change")
    for area in ("CRZ","ER"):
        for series in ("daily_vmt_agps","daily_vmt_cvd","indexed_average_vmt"):
            group={r["period"]:r for r in t["vmt"] if r["area"]==area and r["series"]==series}
            check(set(group)=={"01","02","03","04","05","feb_may"},"VMT months")
            for side,year in (("pre",2024),("post",2025)):
                days={m:calendar.monthrange(year,m)[1] for m in range(2,6)}
                avg=sum(n*float(group[f"{m:02}"][side+"_daily"]) for m,n in days.items())/sum(days.values())
                approx(avg,group["feb_may"][side+"_daily"],area+" "+series)
    print("OK  Roadway totals, first-week benchmark and calendar-weighted mileage")

def trips(t):
    monthly=t["subway_monthly"]
    for r in monthly:
        approx(r["days"],calendar.monthrange(int(r["year"]),int(r["month"]))[1],"Month length")
        approx(r["daily"],float(r["total"])/int(r["days"]),"Monthly subway trips")
    for pair in t["subway_comparisons"]:
        for side in ("pre","post"):
            rows=[r for r in monthly if r["year"]==pair[side+"_year"] and int(r["month"]) in range(2,6)]
            check(len(rows)==4,"Subway coverage")
            for col in ("days","total"):
                approx(sum(float(r[col]) for r in rows),pair[side+"_"+col],"Subway "+col)
    primary=next(r for r in t["subway_comparisons"] if r["post_year"]=="2025")
    approx(primary["change_pct"],7.55475037,"Inbound subway rate")
    for key,days,pct in (("taxi_official",(121,120),1.182812),("taxi_calendar",(121,120),-.512734),
                         ("taxi_balanced",(112,112),-.953511)):
        rows={r["service"]:r for r in t[key]}
        total=rows.pop("all_services")
        check(set(rows)=={"fhv","fhvhv","green","yellow"}, key)
        for side,n in zip(("pre","post"),days):
            check(all(int(r[side+"_days"])==n for r in t[key]),key+" exposure")
            approx(sum(int(r[side+"_total"]) for r in rows.values()),total[side+"_total"],key)
        approx(total["change_pct"],pct,key)
    for r in t["taxi_cleaning"]:
        approx(r["retained_pct"],100*int(r["kept_rows"])/int(r["raw_rows"]),"Retention")
    flags=0
    for r in t["taxi_zone_sensitivity"]:
        flag=float(r["placebo_low_pct"])>0 or float(r["placebo_high_pct"])<0
        check(str(flag)==r["placebo_excludes_zero"],"Placebo flag")
        flags+=int(flag)
    check(flags==9,"Check pre-policy intervals")
    for side in ("pre","post"):
        approx(sum(float(r[side+"_daily"]) for r in t["income"] if r["mode"]=="Subway OD"),
               primary[side+"_daily"],"Subway origin reconciliation")
    taxi=[r for r in t["income"] if r["mode"]=="Taxi/FHV"]
    approx(100*(sum(float(r["post_daily"]) for r in taxi)/sum(float(r["pre_daily"]) for r in taxi)-1),
           -.49439628,"Matched taxi origin change")
    for r in t["income"]:
        check((float(r["pre_daily"])<25)==(r["change_pct"]==""),"Small-baseline rule")
    shifts=[int(r["Q1_rank_shift"]) for r in t["income_sensitivity"]
            if r["mode"]=="Subway OD" and r["variant"].endswith("tract_median_quartiles")]
    check(shifts==[3,3],"Subway Q1 rank change")
    fares=t["fair_fares"]
    for year,group in {(r["pre_year"],r["group"]) for r in fares}:
        rows=[r for r in fares if (r["pre_year"],r["group"])==(year,group)]
        for side in ("pre","post"):
            approx(sum(float(r[side+"_share_pct"]) for r in rows),100,"Fare shares")
        for r in rows:
            approx(float(r["post_share_pct"])-float(r["pre_share_pct"]),r["share_change_pp"],"Share change")
    print("OK  Subway, taxi services, zone diagnostics, origin groups and fare shares")

if __name__=="__main__":
    try:
        file_checks()
        reader_check()
        tables=read_tables()
        road(tables)
        trips(tables)
    except (ValueError, OSError, KeyError, SyntaxError, StopIteration, ZeroDivisionError) as exc:
        sys.exit(f"Release check failed: {exc}")
    print("PASS  Local checks only. No new downloads or model fitting.")
