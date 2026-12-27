"""Draw the five publication figures from the distributed CSV tables."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
mpl.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#142D43",
                     "axes.spines.top": False, "axes.spines.bottom": False,
                     "axes.spines.left": False, "axes.spines.right": False})
INK = "#142D43"
MUTED = "#415E71"
GRID = "#D6E1E6"
TEAL = "#00796F"
BLUE = "#275A99"
OCHRE = "#B35320"
LIGHT = "#E9F2F5"
SERVICES = {"yellow": "Yellow taxi", "fhvhv": "High-volume FHV",
            "fhv": "Traditional FHV", "green": "Green taxi"}

def read(name):
    with (ROOT / "results" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def signed(n, decimals=2, suffix="%"):
    return f"{n:+,.{decimals}f}{suffix}".replace("-", "−")

def label(fig, x, y, s, size=12, color=INK, bold=False, align="left"):
    return fig.text(x, y, s, fontsize=size, color=color, ha=align, va="center",
                    weight="bold" if bold else "normal")

def page(number, section, heading, deck, h=5.4):
    f = plt.figure(figsize=(11.4, h), facecolor="white")
    label(f, .038, 1-.32/h, f"{number:02d}    /    {section.upper()}", 10.2, TEAL, True)
    label(f, .038, 1-.71/h, heading, 19.2, INK, True)
    label(f, .038, 1-1.08/h, deck, 11.6, MUTED)
    return f

def finish(f, filename, note):
    h = f.get_figheight()
    f.add_artist(Line2D([.038,.962],[.53/h,.53/h],color=GRID,lw=.9,transform=f.transFigure))
    label(f, .038, .29/h, note, 9.8, MUTED)
    f.canvas.draw()
    renderer = f.canvas.get_renderer()
    texts = [t for t in f.findobj(mpl.text.Text) if t.get_visible() and t.get_text()]
    boxes = [(t, t.get_window_extent(renderer)) for t in texts]
    for i, (t, box) in enumerate(boxes):
        if box.width == 0 or box.height == 0:
            continue
        if not f.bbox.contains(*box.min) or not f.bbox.contains(*box.max):
            raise ValueError(f"Off-page label: {t.get_text()}")
        for u, other in boxes[:i]:
            if other.width and other.height and box.overlaps(other):
                raise ValueError(f"Overlapping labels: {t.get_text()} / {u.get_text()}")
    f.savefig(OUT / (filename + ".png"), dpi=160, facecolor="white",
              metadata={"Software":"Matplotlib"})
    plt.close(f)

def rail(f, left, width, bottom, top, rows, limits, ticks, unit="%"):
    a = f.add_axes([left,bottom,width,top-bottom])
    a.set(xlim=limits, ylim=(rows-.5,-.5), yticks=[], xticks=ticks)
    a.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}{unit}".replace("-","−")))
    a.tick_params(axis="x", length=0, pad=6, colors=MUTED, labelsize=10)
    a.set_axisbelow(True)
    a.grid(axis="x", color=GRID, linewidth=.8)
    a.axvline(0, color=MUTED, linewidth=1.1)
    return a

def center(i, n, bottom, top):
    return top - (i+.5)*(top-bottom)/n

def heading(f, x, y, text, align="right"):
    label(f,x,y,text,10,MUTED,True,align)

def subway():
    rows = sorted(read("subway_comparisons"), key=lambda r:int(r["post_year"]))
    daily = [float(rows[0]["pre_daily"])] + [float(r["post_daily"]) for r in rows]
    years = [rows[0]["pre_year"]] + [r["post_year"] for r in rows]
    f = page(1, "Subway trips", "Inbound subway travel was already growing before tolling",
             "Estimated trips per day from outside the CBD to a station inside it, February–May of each year.", 5.8)
    a = f.add_axes([.114,.26,.84,.46])
    a.set_ylim(0,1_000_000)
    a.set_xlim(-.52,3.52)
    a.set_xticks(range(4),years,weight="bold",fontsize=12)
    a.set_yticks([0,250000,500000,750000],["0","250k","500k","750k"])
    a.tick_params(length=0, pad=7, colors=MUTED)
    a.set_axisbelow(True)
    a.grid(axis="y",color=GRID)
    a.bar(range(4),daily,width=.58,color=[BLUE,BLUE,BLUE,TEAL])
    for i, value in enumerate(daily):
        a.text(i,value+20000,f"{value:,.0f}",ha="center",va="bottom",weight="bold",fontsize=13)
        delta = signed(float(rows[i-1]["change_pct"])) if i else "Base year"
        label(f,.114+.84*(i+.52)/4.04,.147,delta,11,TEAL if i==3 else MUTED,True,"center")
    finish(f,"01-subway","Source  /  MTA origin–destination estimates. Percentages compare each four-month daily average with the prior year.")

def mileage():
    lookup = {(r["area"],r["series"]):r for r in read("vmt") if r["period"]=="feb_may"}
    f = page(2, "Road mileage", "Both models show less driving inside the toll zone",
             "Change in modeled vehicle miles per day, February–May 2025 versus the same months of 2024.")
    b, t = .198, .656
    a = rail(f,.357,.46,b,t,4,(-15.5,.45),[-15,-10,-5,0])
    for x, title in [(.038,"Road area"),(.222,"Model"),(.428,"Change in daily mileage"),(.957,"Change")]:
        heading(f,x,t+.058,title,"left" if x<.95 else "right")
    for i,(area,model) in enumerate([("CRZ","agps"),("CRZ","cvd"),("ER","agps"),("ER","cvd")]):
        value = float(lookup[area,"daily_vmt_"+model]["change_pct"])
        y = center(i,4,b,t)
        color = BLUE if model=="agps" else TEAL
        if i%2==0:
            label(f,.038,y,"Toll zone" if i==0 else "Excluded roads",11.8,INK,True)
        label(f,.222,y,model.upper(),11.6,color,True)
        a.barh(i,value,height=.45,color=color)
        label(f,.957,y,signed(value),12.3,INK,True,"right")
    finish(f,"02-road-mileage","Source  /  MTA vehicle miles traveled. AGPS uses aggregated GPS data. CVD uses connected vehicle data.")

def services():
    lookup = {r["service"]:r for r in read("taxi_official")}
    f = page(3,"Taxi and for-hire trips","Yellow taxi gains offset a drop in high-volume trips",
             "Change in average daily passenger trips entering the CBD, February–May 2025 versus 2024.",5.8)
    b,t=.188,.675
    a = rail(f,.267,.424,b,t,5,(-3000,3000),[-2500,0,2500],"")
    for x,s in [(.038,"Service"),(.476,"Trips per day gained or lost"),(.826,"Trips/day"),(.96,"Change")]:
        heading(f,x,t+.055,s,"left" if x<.1 else ("center" if x<.5 else "right"))
    for i,(key,name) in enumerate([*SERVICES.items(),("all_services","All four services")]):
        r=lookup[key]
        val=float(r["post_daily"])-float(r["pre_daily"])
        y=center(i,5,b,t)
        color=INK if i==4 else TEAL if val>=0 else OCHRE
        a.barh(i,val,height=.46,color=color)
        label(f,.038,y,name,11.8,INK,i==4)
        label(f,.826,y,signed(val,0,""),12.1,color,True,"right")
        label(f,.96,y,signed(float(r["change_pct"])),11.7,INK,i==4,"right")
    finish(f,"03-taxi-services","Source  /  MTA Entering CBD series. FHV means for-hire vehicle. Totals use unrounded rates and each year's calendar days.")

def income():
    rows=read("income")
    f=page(4,"Origin-area income","The largest percentage gain came from a smaller base",
           "Estimated inbound subway trips by income of the boarding area, February–May 2024 and 2025.",5.65)
    b,t=.192,.67
    a=rail(f,.427,.278,b,t,4,(0,25000),[0,10000,20000],"")
    for x,s in [(.038,"Origin group"),(.374,"2024 trips/day"),(.565,"Added trips per day"),(.831,"Added/day"),(.96,"Change")]:
        heading(f,x,t+.055,s,"left" if x<.1 else ("center" if x==.565 else "right"))
    for i,name in enumerate(["Q1 · Lower","Q2 · Lower-middle","Q3 · Upper-middle","Q4 · Higher"]):
        r = next(r for r in rows if r["mode"]=="Subway OD" and r["group"].startswith(name[:2]))
        v=float(r["post_daily"])-float(r["pre_daily"])
        y=center(i,4,b,t)
        a.barh(i,v,height=.47,color=TEAL if i==2 else BLUE)
        label(f,.038,y,name,11.7,INK,True)
        label(f,.374,y,f'{float(r["pre_daily"]):,.0f}',12,MUTED,False,"right")
        label(f,.831,y,signed(v,0,""),12,TEAL if i==2 else INK,True,"right")
        label(f,.96,y,signed(float(r["change_pct"])),12,TEAL if i==0 else INK,True,"right")
    finish(f,"04-income-origins","Sources  /  MTA and 2019–23 ACS. Groups describe places. Missing and nonresidential origins remain in the overall total.")

def zones():
    rows=read("taxi_zone_sensitivity")
    f=page(5,"Comparison zones","Estimates depend on which zones serve as comparisons",
           "Relative change in all destination drop-offs. Lines show 95% model intervals for each set of comparison zones.",8.35)
    order=["primary_nonadjacent_north","alternative_immediate_boundary","alternative_broad_north"]
    groups=["North · 5","Boundary · 5","Broad north · 11"]
    colors=[BLUE,OCHRE,TEAL]
    b,t=.125,.77
    for i,(service,name) in enumerate(SERVICES.items()):
        label(f,.038,center(i*3+1,12,b,t),name.replace(" FHV","\nFHV"),11.5,INK,True)
        for j,g in enumerate(groups):
            label(f,.20,center(3*i+j,12,b,t),g,10.3,colors[j],False)
    for j,(left,period,field,prefix) in enumerate([(.39,"2024 to 2025","estimate_pct",""),(.703,"2023 to 2024 · placebo","placebo_pct","placebo_")]):
        a=rail(f,left,.185,b,t,12,(-35,25),[-30,-15,0,15])
        label(f,left,t+.044,period,11.6,INK,True)
        for i,key in enumerate(SERVICES):
            for k,group in enumerate(order):
                data=next(r for r in rows if r["service"]==key and r["control_set"]==group)
                val=float(data[field])
                lo,hi=[float(data[prefix+c+"_pct"]) for c in ("low","high")]
                if not -35<lo<=val<=hi<25:
                    raise ValueError((key,group,lo,val,hi))
                row=3*i+k
                a.errorbar(val,row,xerr=[[val-lo],[hi-val]],fmt=["o","^","s"][k],
                           color=colors[k],markersize=6,elinewidth=1.65,capsize=3)
                label(f,left+.265,center(row,12,b,t),signed(val,1),10.8,INK,False,"right")
    for i in [3,6,9]:
        y=t-i*(t-b)/12
        f.add_artist(Line2D([.038,.965],[y,y],color=GRID,linewidth=.95,transform=f.transFigure))
    finish(f,"05-zone-comparisons","Source  /  TLC destination-zone models. The placebo compares two years before tolling. Intervals are unadjusted for multiple tests.")

if __name__=="__main__":
    for draw in (subway,mileage,services,income,zones):
        draw()
    print(f"Built five figures in {OUT.name}/")
