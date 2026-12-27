"""Make a self-contained reader edition with charts, sources and CSV downloads."""
import argparse
import base64
from pathlib import Path
import mistune
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DOCS = {"REPORT.md": "report", "METHODS.md": "methods", "DATA_SOURCES.md": "sources",
        "DATA_DICTIONARY.md": "tables", "REPRODUCIBILITY.md": "reproduction", "NOTICE.md": "citation"}
MARKDOWN = mistune.create_markdown(escape=True, plugins=["table"])

def data_url(path, mime):
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")

def chapter(filename):
    ident = DOCS[filename]
    doc = BeautifulSoup(MARKDOWN((ROOT / filename).read_text(encoding="utf-8")), "html.parser")
    for link in doc.find_all("a"):
        href = link["href"]
        if href in DOCS:
            link["href"] = "#" + DOCS[href]
        elif href.startswith("https://"):
            continue
        elif href=="results/":
            link["href"]="#tables"
        elif href.endswith(".csv"):
            path = ROOT / href
            link["href"]=data_url(path, "text/csv")
            link["download"]=path.name
            link["title"]="Download " + path.name
        elif href.startswith(("notebooks/", "scripts/")) or href in ("requirements.txt","CITATION.cff","SHA256SUMS","SOURCE_SHA256SUMS"):
            # The source notebooks and scripts are in the companion repository.
            link.replace_with(link.get_text() + " (" + href + ")")
        else:
            raise ValueError(f"Unknown local link {href}")
    for img in doc.find_all("img"):
        img["src"]=data_url(ROOT / img["src"], "image/png")
        p=img.parent
        p.name="figure"
        p["tabindex"]="0"
        p["aria-label"]=img["alt"]
    for table in doc.find_all("table"):
        table.wrap(doc.new_tag("div", attrs={"class":"scroll","tabindex":"0"}))
    if ident=="report":
        doc.h1.find_next_sibling("p")["class"]="byline"
        for i,heading in enumerate(doc.find_all("h2")):
            heading["id"]=["design","subway","roads","taxis","income","causation","conclusion"][i]
        for p in doc.find_all("p"):
            if p.get_text().startswith("Evidence"):
                p["class"]="evidence"
    if ident=="tables":
        note=doc.new_tag("p",attrs={"class":"evidence"})
        note.string="Each table title downloads its CSV from this document. The companion repository contains the notebook and script files."
        doc.h1.insert_after(note)
    return ('<section id="'+ident+'">' + str(doc)
            + '<p class="back"><a href="#top">Back to contents ↑</a></p></section>')

STYLE="""
*{box-sizing:border-box}
:root{--ink:#142d43;--sub:#425c70;--sea:#006c64;--thin:#d2e0e4;--pale:#eff7f5}
body{margin:0;background:#fff;color:var(--ink);font:18px/1.64 -apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif}
header{background:#102d43;color:white;border-bottom:5px solid #18897c}
.inner,section{width:min(94%,960px);margin:auto;padding:0 32px}
header .inner{padding-top:24px;padding-bottom:24px}
header b{font-size:13px;letter-spacing:.135em;text-transform:uppercase}
nav{display:flex;flex-wrap:wrap;gap:6px 21px;margin-top:12px}
nav a{color:white;font-size:15px;text-decoration-color:#79b7b6}
a{color:var(--sea);text-underline-offset:3px;text-decoration-thickness:1px}
a:focus-visible,figure:focus-visible,.scroll:focus-visible{outline:3px solid #db7d35;outline-offset:3px}
section{padding-top:52px;padding-bottom:36px;border-bottom:1px solid var(--thin)}
section:not(#report){font-size:16.5px}
h1,h2,h3{line-height:1.17;text-wrap:balance;margin:1.55em 0 .6em;letter-spacing:-.025em}
h1{font:700 clamp(35px,5.4vw,58px)/1.08 Georgia,serif;margin:0 0 22px;letter-spacing:-.036em}
section:not(#report) h1{font-size:38px}
h2{font-size:clamp(25px,3.8vw,33px);border-top:1px solid var(--thin);padding-top:25px}
h3{font-size:22px}
p,li{max-width:78ch;overflow-wrap:anywhere}
p{margin:.85em 0}
li{margin-bottom:9px}
.byline,.evidence,.back{font-size:15.5px;color:var(--sub)}
.byline{margin:10px 0 32px;line-height:1.6}
.byline strong{color:var(--sea)}
.byline + p{font:normal clamp(20px,2.4vw,24px)/1.52 Georgia,serif}
.evidence{background:var(--pale);padding:14px 18px;max-width:none;border-left:3px solid var(--sea)}
figure,.scroll{margin:26px 0;overflow-x:auto}
figure{border:1px solid var(--thin);background:white}
img{display:block;width:100%;min-width:670px;height:auto}
table{width:100%;border-collapse:collapse;font:15px/1.48 -apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:12px 13px;border-bottom:1px solid var(--thin);vertical-align:top;min-width:108px}
th{color:white;background:var(--ink);font-size:14px}
tbody tr:nth-child(even){background:#f3f7f8}
td:first-child{min-width:168px;font-weight:530}
code{font: .89em/1.55 ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere}
pre{background:#f2f6f7;padding:20px;white-space:pre-wrap;overflow-wrap:anywhere}
.back{margin-top:28px}
footer{padding:28px 0 42px;font-size:14px;color:var(--sub)}
@media(max-width:650px){body{font-size:17px}.inner,section{padding-left:12px;padding-right:12px}section{padding-top:32px}
header b{font-size:11px}nav{gap:4px 14px}nav a{font-size:14px}section:not(#report) h1{font-size:30px}
th,td{padding:10px}figure, .scroll{border-right:2px solid #bfd6db}}
@media print{@page{margin:16mm}body,section:not(#report){font-size:10pt}.inner,section{width:100%;padding:0}
header,footer,nav,.back{display:none}section:not(#report){break-before:page}h1{font-size:28pt}h2{font-size:18pt}
h3{font-size:13pt}h1,h2,h3{break-after:avoid}figure,tr,pre,.evidence{break-inside:avoid}
figure,.scroll{overflow:visible}img{min-width:0}table,th{font-size:8.5pt}td,th{padding:5px;min-width:0!important}
th{background:#eee;color:var(--ink)}a{color:inherit}.byline+p{font-size:13pt}.evidence{font-size:9pt}}
"""

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,nargs="?",default=ROOT/"outputs"/"report.html")
    dest=parser.parse_args().output
    links=[("report","Findings"),("subway","Subway"),("roads","Roads"),("taxis","Taxis"),
           ("income","Income"),("causation","Causal limits"),("methods","Methods"),
           ("sources","Sources"),("tables","CSV tables"),("reproduction","Rebuild"),("citation","Cite")]
    nav="".join(f'<a href="#{i}">{title}</a>' for i,title in links)
    sections="".join(chapter(f) for f in DOCS)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Travel in Manhattan after congestion pricing began</title>
<meta name="author" content="NYC Congestion Pricing Analysis Sources"><style>{STYLE}</style></head>
<body id="top"><header><div class="inner"><b>NYC Congestion Pricing Analysis &nbsp; / &nbsp; Research report</b>
<nav aria-label="Contents">{nav}</nav></div></header>
<main>{sections}</main><footer><div class="inner">NYC Congestion Pricing Analysis Sources · Version 1.0.0 · Independent research</div></footer>
</body></html>""",encoding="utf-8")
    print("Built",dest.name)

if __name__=="__main__":
    main()
