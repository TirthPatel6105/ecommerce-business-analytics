"""Reconcile source -> CSV -> saved Excel caches without editing the XLSX."""
from pathlib import Path
from decimal import Decimal
import os,csv,collections,math,zipfile,re,json,statistics
import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
from scipy.special import stdtr
from scipy import stats
from datetime import datetime,timedelta
os.chdir(Path(__file__).resolve().parents[1])
def read(n):return pd.read_csv("data/processed/"+n+".csv",float_precision="round_trip")
def cents(v):return int(round(Decimal(v)*100))
def zero():return [0,0,0,0]
checks=[]
def match(label,x,y,tol=.000001):
    ok=(math.isclose(x,y,rel_tol=1e-10,abs_tol=tol) if isinstance(x,(int,float,np.number)) and isinstance(y,(int,float,np.number)) else x==y)
    checks.append((label,x,y,"OK" if ok else "REVIEW"))
    if not ok:print("REVIEW",label,str(x)[:90],str(y)[:90])
orders=collections.defaultdict(zero)
people=collections.defaultdict(set)
customers=collections.defaultdict(zero)
linekeys=set()
history={}; sums=collections.Counter();cat=collections.Counter()
with open("data/raw/DataCoSupplyChainDataset.csv",encoding="latin1",newline="") as f:
    for v in csv.DictReader(f):
        line=v["Order Item Id"]
        assert line not in linekeys
        linekeys.add(line)
        sums[v["Order Status"]]+=1
        if v["Order Status"]!="COMPLETE":continue
        id=int(v["Order Id"]);uid=int(v["Customer Id"])
        people[uid].add(id)
        sku=int(v["Product Card Id"])
        cat[sku]+=cents(v["Order Item Total"])
        for acc in [orders[id],customers[uid]]:
            acc[0]+=cents(v["Order Item Total"])
            acc[1]+=cents(v["Order Profit Per Order"])
            acc[2]+=int(v["Order Item Quantity"])
            acc[3]+=1
        stamp=datetime.strptime(v["order date (DateOrders)"],"%m/%d/%Y %H:%M")
        if id not in history:history[id]=[stamp,uid,v["Customer Segment"],int(v["Late_delivery_risk"]),0,0]
        history[id][4]+=cents(v["Order Item Discount"])
        history[id][5]+=cents(v["Sales"])
o=read("orders")
u=read("customers")
p=read("products")
match("All lines",len(linekeys),180519)
match("Complete lines",sums["COMPLETE"],len(read("lines")))
match("All status counts",dict(sums)==dict(zip(read("status").Status,read("status").Lines)),True)
match("Orders",len(orders),len(o))
match("Customers",len(customers),len(u))
match("Order-level differences",sum(orders[i.Order]!=[round(i.Revenue*100),round(i.Profit*100),i.Units,i.Lines] for i in o.itertuples()),0)
match("Customer-level differences",sum(customers[i.Customer][:2]!=[round(i.Monetary*100),round(i.Profit*100)] or len(people[i.Customer])!=i.Frequency for i in u.itertuples()),0)
match("SKU-level differences",sum(cat[i.Product]!=round(i.Revenue*100) for i in p.itertuples()),0)
match("Ties in product revenue",p.Revenue.duplicated().sum(),0)
match("Ties in product profit",p.Profit.duplicated().sum(),0)
match("Multi-line example",orders[5]==[98707,39009,10,5],True)
money,profit,units,lines=map(sum,zip(*orders.values()))
money/=100;profit/=100
n=len(orders)
loss=sum(v[1]<0 for v in orders.values())
a=sorted(v[0]/100 for v in orders.values())
avg=statistics.mean(a);sd=statistics.stdev(a)
def quantile(p):
    k=(n-1)*p;i=math.floor(k)
    return a[i]+(a[i+1]-a[i])*(k-i)
q1=quantile(.25);q3=quantile(.75);iqr=q3-q1
s3=sum(((v-avg)/sd)**3 for v in a)*n/((n-1)*(n-2))
s4=sum(((v-avg)/sd)**4 for v in a)*n*(n+1)/((n-1)*(n-2)*(n-3))-3*(n-1)**2/((n-2)*(n-3))
desc=[avg,statistics.median(a),statistics.mode(a),min(a),max(a),max(a)-min(a),sd**2,sd,sd/avg,q1,q3,iqr,quantile(.9),quantile(.95),quantile(.99),s3,s4,q1-1.5*iqr,q3+1.5*iqr]
tail=[v for v in a if v<desc[-2] or v>desc[-1]]
match("Outlier flags",len(tail),o.Extreme.sum())
match("Z-score flags",sum(abs(v-avg)>3*sd for v in a),int((o.Z.abs()>3).sum()))
# Recreate first observations from raw order IDs and timestamps.
groups=[([],[]),([],[]),([],[])]
for person,ids in people.items():
    dates=sorted(ids,key=lambda k:(history[k][0],k));key=dates[0];d,_,seg,late,off,gross=history[key]
    if d>=datetime(2017,10,1):continue
    groups[0][0 if off/gross>=.12 else 1].append(orders[key][1]/orders[key][0])
    if seg!="Home Office":groups[1][0 if seg=="Corporate" else 1].append(orders[key][0]/100)
    if d+timedelta(days=180)<datetime(2017,10,1):
        groups[2][1-late].append(int(len(dates)>1 and history[dates[1]][0]-d<=timedelta(days=180)))
test=read("tests");ps=[]
for k,(x,y) in enumerate(groups):
    row=test.iloc[k];m=len(x);l=len(y);mx=statistics.mean(x);my=statistics.mean(y)
    if k<2:
        v=statistics.variance(x)/m;w=statistics.variance(y)/l
        df=(v+w)**2/(v*v/(m-1)+w*w/(l-1));se=math.sqrt(v+w)
        z=(mx-my)/se;pv=2*stdtr(df,-abs(z));h=stats.t.ppf(.975,df)*se
        effect=(mx-my)/math.sqrt(((m-1)*m*v+(l-1)*l*w)/(m+l-2))*(1-3/(4*(m+l)-9))
    else:
        pooled=(sum(x)+sum(y))/(m+l)
        z=(mx-my)**2/(pooled*(1-pooled)*(1/m+1/l));pv=math.erfc(math.sqrt(z/2));df=1
        h=1.95996398454*math.sqrt(mx*(1-mx)/m+my*(1-my)/l);effect=math.sqrt(z/(m+l))
    for field,value in zip("N1 N2 Mean1 Mean2 Gap Statistic Df P Low High Effect".split(),[m,l,mx,my,mx-my,z,df,pv,mx-my-h,mx-my+h,effect]):
        match(f"H{k+1} {field}",row[field],value)
    ps.append(pv)
running=0
for i,j in enumerate(sorted(range(3),key=lambda j:ps[j])):
    running=max(running,min(1,ps[j]*(3-i)));match(f"H{j+1} Holm",test.Holm[j],running)
# Box and whisker graphic from exact observations, with a row of separate outlier dots.
pos=lambda v:65+v/3000*850
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="248" viewBox="0 0 980 248"><rect width="980" height="248" fill="white"/><g font-family="Calibri,Arial,sans-serif" fill="#12314B"><text x="40" y="32" font-size="21" font-weight="bold">Completed order value (CU)</text><text x="40" y="56" font-size="15">Tukey fences. Whiskers stop at observed values within 1.5 IQR. Jitter separates flagged orders.</text>']
def line(x1,y1,x2,y2):svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#12314B" stroke-width="2"/>')
for v in range(0,3001,500):
    xx=pos(v);line(xx,179,xx,184);svg.append(f'<text x="{xx}" y="204" text-anchor="middle" font-size="14">{v:,}</text>')
low=pos(min(a));high=pos(max(v for v in a if v<=desc[-1]));line(low,122,high,122);line(low,110,low,134);line(high,110,high,134)
svg.append(f'<rect x="{pos(q1)}" y="94" width="{pos(q3)-pos(q1)}" height="56" fill="#9DDED0" stroke="#007E79"/>')
line(pos(desc[1]),94,pos(desc[1]),150)
for i,v in enumerate(tail):svg.append(f'<circle cx="{pos(v):.3f}" cy="{103+i*23%39}" r="2.8" opacity=".52" fill="#AE3832"/>')
svg.append(f'<text x="{pos(desc[1])}" y="85" text-anchor="middle" font-size="14">Median {desc[1]:.2f}</text><text x="40" y="233" font-size="15">Q1 {q1:.2f}    /    Q3 {q3:.2f}    /    Upper fence {desc[-1]:,.2f}    /    {len(tail)} orders beyond the fence</text></g></svg>')
Path("images/Order_value.svg").write_text("".join(svg),encoding="utf8")
print("Verified independent calculations",len(checks),flush=True)

with zipfile.ZipFile("dashboard/Commerce.xlsx") as z:
    ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    names=[s.get("name") for s in wb.iter(ns+"sheet")]
    shared=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        shared=[''.join(i.itertext()) for i in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    vals={};forms={};errors=[];bad=[];nform=nvalid=0
    for j,name in enumerate(names):
        vals[name]={};forms[name]={}
        sh=ET.fromstring(z.read(f"xl/worksheets/sheet{j+1}.xml"))
        nvalid+=len(list(sh.iter(ns+"dataValidation")))
        for cell in sh.iter(ns+"c"):
            loc=cell.get('r')
            v=cell.findtext(ns+'v')
            if cell.get('t')=='e':errors.append((name,loc,str(v)[:80]))
            if v is not None:
                if cell.get("t")=="s":v=shared[int(v)]
                elif cell.get("t","n")=="n" and v!="":v=float(v)
                vals[name][loc]=v
            f=cell.find(ns+"f")
            if f is not None:
                nform+=1;forms[name][loc]=f.text
                if "#REF!" in str(f.text):bad.append((name,loc))
    print("Tabs, formulas, validations",len(names),nform,nvalid)
    match("Formula errors",len(errors),0);match("Broken references",len(bad),0)
    if errors:print(errors[:5])
    def ck(s,a,v,tol=.000001):match(s+"!"+a,vals[s].get(a),v,tol)
    for k,v in dict(B9=money,E9=profit,H9=profit/money,K9=n,B13=units,E13=avg,H13=loss/n,K13=money/units).items():ck("Overview",k,v,.00001)
    for k,v in dict(B6=len(people),E6=sum(len(i)>1 for i in people.values())/len(people),H6=money/len(people),K6=(u.Group=="At risk").sum()).items():ck("Customers",k,v)
    for k,v in dict(B6=len(p),E6=p.Share.iloc[:8].sum(),H6=(p.Profit<0).sum(),K6=(p.ABC=="A").sum()).items():ck("Merchandise",k,v)
    for k,v in dict(B6=avg,E6=desc[1],H6=desc[-1],K6=len(tail)).items():ck("Evidence",k,v)
    for i,v in enumerate(desc):ck("Statistics","C"+str(i+6),v)
    for k,v in dict(C5="Base",D19=90000,D20=10000,D21=1/9,D22=500,D23=1250,D24=1000,D25=0,D26=0).items():ck("Simulator",k,v)
    for k in range(6,24):ck("Audit","F"+str(k),"OK")
    for i,rec in enumerate(read("segments").itertuples()):
        for c,v in zip("BCDEH",[rec.Group,rec.Buyers,rec.Net,rec.Profit,rec.High]):ck("Regions",c+str(i+40),v,.001)
    for i,k in enumerate("CDEFG"):
        for j,h in enumerate("CDEFG"):
            ck("Statistics",k+str(28+j),stats.pearsonr(o.iloc[:,[16,17,13,19,18][i]],o.iloc[:,[16,17,13,19,18][j]])[0])
            ck("Statistics",k+str(37+j),stats.spearmanr(o.iloc[:,[16,17,13,19,18][i]],o.iloc[:,[16,17,13,19,18][j]])[0])
    for i in range(3):
        for c,key in zip("HIJKLM P".replace(" ",""),"Statistic Df P Low High Effect Holm".split()):ck("Inference",c+str(6+i),test[key][i])
    for c,v in zip("CDE",[money,profit,n]):
        g=next(k[1:] for k,vv in vals["Pivot"].items() if vv=="Grand Total")
        ck("Pivot",c+g,v,.001)
    ck("Pivot","C16",money,.001)
    for i in range(12):
        mo=o[o.Month.str[-2:]==str(i+1).zfill(2)]
        for c,val in zip("DEF",[mo.Revenue.sum(),mo.Profit.sum(),len(mo)]):ck("Mix",c+str(i+192),val,.001)
    chartfiles=[nm for nm in z.namelist() if re.search(r"charts/chart\d+\.xml$",nm)]
    ranges=[]
    for name in chartfiles:
        chart=ET.fromstring(z.read(name))
        for elem in chart.iter():
            if not elem.tag.endswith('}f'):continue
            v=elem.text or ""
            ranges.append((name,v))
            m=re.fullmatch(r"'?([^'!]+)'?!\$([A-Z]+)\$(\d+):\$\2\$(\d+)",v)
            if m:
                sheet,col,a1,a2=m.groups()
                match(v,sum(col+str(i) in vals[sheet] for i in range(int(a1),int(a2)+1)),int(a2)-int(a1)+1)
            else:match("Chart reference "+v,"#REF!" in v,False)
    match("At least eleven charts",len(chartfiles)>=11,True)
    match("Native pivot",any(re.search(r'pivotTables/pivotTable\d*\.xml$',v) for v in z.namelist()),True)
    Path("qa/chart_ranges.txt").write_text("\n".join(k+"  "+v for k,v in ranges),encoding="utf8")
pd.DataFrame(checks,columns=["Check","Calculated","Expected","Result"]).to_csv("qa/checks.csv",index=False)
print("Total checks",len(checks),"exceptions",sum(k[-1]!="OK" for k in checks))
assert all(k[-1]=="OK" for k in checks)

