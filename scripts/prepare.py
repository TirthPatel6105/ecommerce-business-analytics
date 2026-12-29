"""DataCo v5. Rebuild the fixed portfolio snapshot from the original CSVs."""
from pathlib import Path
import json, hashlib, sys, os
import pandas as pd
import numpy as np
from scipy import stats
root=Path(__file__).resolve().parents[1]
os.chdir(root)
out=Path("data/processed")
raw=Path("data/raw/DataCoSupplyChainDataset.csv")
for folder in (out,Path("qa"),Path("docs"),Path("dashboard"),Path("images")): folder.mkdir(parents=True,exist_ok=True)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
if digest(raw)!="fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6" and "--new" not in sys.argv:
    raise ValueError("Unexpected source. Review schema, calendar and scope before --new.")
d=pd.read_csv(raw,encoding="latin1")
desc=pd.read_csv("data/raw/DescriptionDataCoSupplyChain.csv",encoding="latin1")
notes=dict(zip(desc.FIELDS.str.strip().str.lower(),desc.DESCRIPTION.str.lstrip(": ")))
dictionary=pd.DataFrame({"Source":d.columns,"Type":d.dtypes.astype(str),"Missing":d.isna().sum(),"MissingPct":(100*d.isna().mean()).round(5),"Distinct":d.nunique(),"PublisherMeaning":[notes.get(x.strip().lower(),"Order destination postal code (absent from publisher dictionary)") for x in d]})
names="Payment Transit Scheduled Benefit PerCustomer Delivery Late CategoryID Category City Country Email First Customer Surname Password Segment State Street Zip DeptID Department Lat Lon Market Destination ShipCountry Buyer Date Order SKU Discount Rate Line Price Ratio Units Gross Revenue Profit Region Province Status Postal Product PCategory Description Image Name Retail Stock Ship Mode".split()
dictionary["Alias"]=names
dictionary["TrimRows"]=[int((d[c].dropna().str.strip()!=d[c].dropna()).sum()) if d[c].dtype=='object' else 0 for c in d]
dictionary.to_csv("docs/Field_profile.csv",index=False)
exact=int(d.duplicated().sum())
d.columns=names
for c in ["Date","Ship"]:
    d[c]=pd.to_datetime(d[c],format="%m/%d/%Y %H:%M",errors="raise")
for c in ["Category","Department","Segment","Market","Region","Name","Status","Delivery","Mode"]:
    d[c]=d[c].str.strip()
keys="Line Order Customer Date Ship Market Region Segment Department Category Product Name Price Units Gross Discount Rate Revenue Profit Status Delivery Late Mode".split()
assert not d[keys].isna().any().any()
assert d.Line.is_unique and not exact and (d.Customer==d.Buyer).all() and (d.Product==d.SKU).all()
assert d.groupby("Order")["Customer Date Ship Market Region Status Segment Delivery Late".split()].nunique().max().max()==1
assert d.groupby("Customer").Segment.nunique().max()==1
assert d.groupby("Product")[["Name","Category","Department"]].nunique().max().max()==1
assert (d.Benefit==d.Profit).all() and (d.PerCustomer==d.Revenue).all()
audit={"lines":len(d),"orders":d.Order.nunique(),"customers":d.Customer.nunique(),"multi":int((d.groupby('Order').size()>1).sum()),"exact_duplicates":exact,"extra_line_keys":int(d.Line.duplicated().sum()),"negative_sales":int((d.Gross<0).sum()),"bad_units":int((d.Units<=0).sum()),"early_ship":int((d.Ship<d.Date).sum()),"trimmed_cells":int(dictionary.TrimRows.sum()),"discount_invalid":int((~d.Rate.between(0,1)).sum()),"net_residual_max":(d.Gross-d.Discount-d.Revenue).abs().max(),"gross_residual_max":(d.Price*d.Units-d.Gross).abs().max(),"negative_profit":int((d.Profit<0).sum()),"nonpositive_revenue":int((d.Revenue<=0).sum()),"raw_net":d.Revenue.sum(),"raw_profit":d.Profit.sum(),"cat_names_multiple_depts":int((d.groupby("Category").Department.nunique()>1).sum()),"range":[str(d.Date.min()),str(d.Date.max())]}
for c in ["Gross","Price","Discount","Profit","Revenue","Rate"]:
    d[c]=d[c].round(2)
audit["one_cent"]=int(((d.Gross-d.Discount-d.Revenue).abs()>.005).sum())
assert audit["net_residual_max"]<.011 and audit["gross_residual_max"]<.001 and (d.Revenue>0).all()
def aggregates(t,group):
    b=t.groupby(group,as_index=False).agg(Lines=("Line","size"),Orders=("Order","nunique"),Customers=("Customer","nunique"),Units=("Units","sum"),Gross=("Gross","sum"),Discount=("Discount","sum"),Revenue=("Revenue","sum"),Profit=("Profit","sum"))
    b["Margin"]=b.Profit/b.Revenue
    return b
status=aggregates(d,"Status")
status.to_csv(out/"status.csv",index=False)
t=d.loc[d.Status.eq("COMPLETE"),keys].copy()
t["Band"]=pd.cut(t.Rate,[-1,0,.049,.099,.149,.199,1],labels=["Zero","1-4%","5-9%","10-14%","15-19%","20%+"]).astype(str)
t["Month"]=t.Date.dt.to_period("M").astype(str)
t["Year"]=t.Date.dt.year
t["LossLine"]=(t.Profit<0).astype(int)
t.sort_values(["Date","Order","Line"],inplace=True)
t.to_csv(out/"lines.csv",index=False,date_format="%Y-%m-%d %H:%M")
o=t.groupby("Order",as_index=False,sort=False).agg(**{k:(k,"first") for k in "Customer Date Ship Market Region Segment Delivery Late Month Year".split()},Lines=("Line","size"),Products=("Product","nunique"),Units=("Units","sum"),Gross=("Gross","sum"),Discount=("Discount","sum"),Revenue=("Revenue","sum"),Profit=("Profit","sum"))
o["Profit"]=o.Profit.round(2)
o["Margin"]=o.Profit/o.Revenue
o["Effective"]=o.Discount/o.Gross
o["Loss"]=(o.Profit<0).astype(int)
o["New"]=(~o.Customer.duplicated()).astype(int)
o["Cohort"]=o.groupby("Customer").Month.transform("first")
o["Age"]=12*(o.Year-o.Cohort.str[:4].astype(int))+o.Date.dt.month-o.Cohort.str[-2:].astype(int)
o["Z"]=(o.Revenue-o.Revenue.mean())/o.Revenue.std()
q=o.Revenue.quantile([.25,.5,.75])
lo=q[.25]-1.5*(q[.75]-q[.25])
hi=q[.75]+1.5*(q[.75]-q[.25])
o["Extreme"]=(~o.Revenue.between(lo,hi)).astype(int)
o.to_csv(out/"orders.csv",index=False,date_format="%Y-%m-%d %H:%M")
ref=o.Date.max().normalize()+pd.Timedelta(days=1)
u=o.groupby("Customer",as_index=False).agg(Segment=("Segment","first"),First=("Date","min"),Last=("Date","max"),Frequency=("Order","size"),Monetary=("Revenue","sum"),Profit=("Profit","sum"))
u["Recency"]=(ref-u.Last.dt.normalize()).dt.days
p80=u.Monetary.quantile(.80)
u["High"]=(u.Monetary>=p80).astype(int)
def rfm(days):
    return np.select([(u.Frequency>=2)&(u.Recency>days), (u.High==1)&(u.Recency<=days),u.Frequency>=2,u.Recency<=days],["At risk","Active high value","Other repeat","Recent single"],default="Older single")
u["Group"]=rfm(180)
u=u.sort_values(["Monetary","Customer"],ascending=[False,True]).reset_index(drop=True)
u.to_csv(out/"customers.csv",index=False,date_format="%Y-%m-%d %H:%M")
p=aggregates(t,["Product","Name","Department","Category"]).sort_values(["Revenue","Product"],ascending=[False,True]).reset_index(drop=True)
p["Share"]=p.Revenue/p.Revenue.sum()
p["Cumulative"]=p.Share.cumsum()
p["ABC"]=np.select([p.Cumulative-p.Share<.8,p.Cumulative-p.Share<.95],["A","B"],default="C")
p["ProfitRank"]=p.Profit.rank(method="min",ascending=False)
p["Quadrant"]=np.where(p.Revenue>=p.Revenue.quantile(.75),"Top quartile","Other")+np.where(p.Margin<t.Profit.sum()/t.Revenue.sum()," / thin"," / strong")
p.to_csv(out/"products.csv",index=False)
months=sorted(o.Month.unique())
assert months==[str(x) for x in pd.period_range(months[0],months[-1],freq="M")]
coh=o.groupby(["Cohort","Age"]).Customer.nunique().unstack().reindex(index=months,columns=range(len(months)))
for i in range(len(months)):
    coh.iloc[i,:len(months)-i]=coh.iloc[i,:len(months)-i].fillna(0)
coh.to_csv(out/"cohort_counts.csv")
coh.div(coh[0],axis=0).to_csv(out/"retention.csv")
def orderagg(fields):
    b=o.groupby(fields,as_index=False).agg(Orders=("Order","size"),Units=("Units","sum"),Revenue=("Revenue","sum"),Profit=("Profit","sum"),Losses=("Loss","sum"),Firsts=("New","sum"),Late=("Late","sum"),Customers=("Customer","nunique"),Mean=("Revenue","mean"))
    b["Margin"]=b.Profit/b.Revenue
    return b
ma=orderagg("Month")
ma["SKUs"]=t.groupby("Month").Product.nunique().values
ma["Markets"]=t.groupby("Month").Market.nunique().values
ma["Single"]=(o.Lines==1).groupby(o.Month).mean().values
ma["ReturnNet"]=o.Revenue.where(o.New==0,0).groupby(o.Month).sum().values
ma.to_csv(out/"months.csv",index=False)
# Only additive measures go into the filterable monthly summary.
book=orderagg(["Year","Month","Market","Segment"])
book["Year"]=book.Year.astype(str).radd("Y")
dep=aggregates(t,["Department","Category"])
disc=aggregates(t,["Band","Segment"])
disc["Losses"]=t.groupby(["Band","Segment"]).LossLine.sum().values
rf=u.groupby("Group",as_index=False).agg(Buyers=("Customer","size"),Net=("Monetary","sum"),Profit=("Profit","sum"),Recency=("Recency","median"),High=("High","sum"))
reg=orderagg(["Market","Region"])
for f,b in [("regions",reg),("segments",rf),("discounts",disc),("categories",dep),("markets",orderagg("Market")),("order_mix",book)]:
    b.to_csv(out/(f+".csv"),index=False)
audit.update({"ref":str(ref.date()),"p80":p80,"multi_complete":int((o.Lines>1).sum()),"distinct_products_multi":int((o.Products>1).sum()),"neg_lines":int(t.LossLine.sum()),"new_net":o.Revenue[o.New==1].sum(),"repeat":int((u.Frequency>=2).sum()),"top5":u.head(int(np.ceil(len(u)*.05))).Monetary.sum()/u.Monetary.sum(),"first_n":int(np.ceil(len(u)*.05)),"at_risk_120":int((rfm(120)=="At risk").sum()),"at_risk_240":int((rfm(240)=="At risk").sum()),"loss_total":o.Profit[o.Loss==1].sum(),"mode":o.Revenue.round(2).mode().tolist(),"lower":lo,"upper":hi,"zcount":int((o.Z.abs()>3).sum()),"complete_net":t.loc[t.Status=='COMPLETE','Revenue'].sum()})
numeric=["Revenue","Profit","Units","Effective","Margin"]
corr=o[numeric].corr()
spearman=o[numeric].corr(method="spearman")
for method,m in [("pearson",corr),("spearman",spearman)]:m.to_csv(out/(method+".csv"))
x=o.Revenue.round(2)
statslist=[x.mean(),x.median(),x.mode().iloc[0],x.min(),x.max(),x.max()-x.min(),x.var(),x.std(),x.std()/x.mean(),q[.25],q[.75],q[.75]-q[.25],x.quantile(.9),x.quantile(.95),x.quantile(.99),x.skew(),x.kurt(),lo,hi]
tail=o.groupby("Extreme",as_index=False).agg(Orders=("Order","size"),Net=("Revenue","sum"),Profit=("Profit","sum"),Mean=("Revenue","mean"),Median=("Revenue","median"))
tail["Margin"]=tail.Profit/tail.Net
tail.to_csv(out/"tails.csv",index=False)
# First complete order per customer. Hold the mix break out of all tests.
o["Next"]=o.groupby("Customer").Date.shift(-1)
a=o[(o.New==1)&(o.Date<"2017-10-01")].copy()
b=a[a.Date+pd.Timedelta(days=180)<pd.Timestamp("2017-10-01")].copy()
b["Again"]=((b.Next-b.Date)<=pd.Timedelta(days=180)).astype(int)
b["Corp"]=(b.Segment=="Corporate").astype(int)
b["Home"]=(b.Segment=="Home Office").astype(int)
b["Hundreds"]=b.Revenue/100
b["TenPts"]=b.Effective*10
b["Trend"]=(b.Date-pd.Timestamp("2015-01-01")).dt.days/365.25
tests=[]
def welch(title,x,y):
    m,n=len(x),len(y)
    v,w=x.var()/m,y.var()/n
    df=(v+w)**2/(v*v/(m-1)+w*w/(n-1))
    ttest=stats.ttest_ind(x,y,equal_var=False)
    delta=x.mean()-y.mean()
    ci=stats.t.interval(.95,df,loc=delta,scale=np.sqrt(v+w))
    effect=delta/np.sqrt(((m-1)*x.var()+(n-1)*y.var())/(m+n-2))*(1-3/(4*(m+n)-9))
    tests.append([title,m,n,x.mean(),y.mean(),delta,ttest.statistic,df,ttest.pvalue,*ci,effect,x.std(),y.std()])
welch("First margin",a.loc[a.Effective>=.12,"Margin"],a.loc[a.Effective<.12,"Margin"])
welch("First basket",a.loc[a.Segment=="Corporate","Revenue"],a.loc[a.Segment=="Consumer","Revenue"])
ct=pd.crosstab(b.Late,b.Again).reindex(index=[1,0],columns=[1,0])
chi,pv,df,ex=stats.chi2_contingency(ct,correction=False)
rates=ct[1]/ct.sum(axis=1)
delta=rates[1]-rates[0]
half=stats.norm.ppf(.975)*np.sqrt(sum(rates*(1-rates)/ct.sum(axis=1)))
tests.append(["Repeat 180d",*ct.sum(axis=1),*rates,delta,chi,df,pv,delta-half,delta+half,np.sqrt(chi/ct.values.sum()),None,None])
tests=pd.DataFrame(tests,columns="Test N1 N2 Mean1 Mean2 Gap Statistic Df P Low High Effect SD1 SD2".split())
idx=tests.P.sort_values().index
tests.loc[idx,"Holm"]=np.minimum(1,np.maximum.accumulate(tests.P.loc[idx]*np.arange(3,0,-1)))
tests.to_csv(out/"tests.csv",index=False)
ct.to_csv(out/"repeat_counts.csv")
a[["Customer","Order","Date","Segment","Revenue","Effective","Margin","Late"]].merge(b[["Customer","Again"]],how="left",on="Customer").to_csv(out/"first_orders.csv",index=False)
# Linear probability model, HC3 covariance for heteroskedastic residuals.
features=["Late","Hundreds","TenPts","Corp","Home","Trend"]
X=np.column_stack((np.ones(len(b)),b[features].values))
y=b.Again.values
beta=np.linalg.lstsq(X,y,rcond=None)[0]
fit=X@beta
e=y-fit
bread=np.linalg.inv(X.T@X)
h=((X@bread)*X).sum(axis=1)
z=X*(e/(1-h))[:,None]
se=np.sqrt(np.diag(bread@(z.T@z)@bread))
r2=1-e@e/((y-y.mean())@(y-y.mean()))
adj=1-(1-r2)*(len(y)-1)/(len(y)-X.shape[1])
regression=pd.DataFrame(dict(Term=["Intercept"]+features,Beta=beta,HC3=se,Low=beta-1.96*se,High=beta+1.96*se))
regression.to_csv(out/"regression.csv",index=False)
audit.update({"expected_min":ex.min(),"r2":r2,"adj":adj,"max_h":h.max(),"fit_min":fit.min(),"fit_max":fit.max(),"rmse":np.sqrt((e**2).mean()),"mature_n":len(b),"mature_end":str(b.Date.max()),"stats":statslist,"sha256":{f.name:digest(f) for f in Path("data/raw").glob("*.csv")}})
def normalize(x):return x.item() if hasattr(x,"item") else str(x)
Path("qa/profile.json").write_text(json.dumps(audit,indent=2,default=normalize),encoding="utf8")
print(status.to_string(index=False),rf.to_string(index=False),tail.to_string(index=False),tests.to_string(index=False),regression.to_string(index=False),ct,sep="\n")
print(p.iloc[:12,[0,1,4,10,11,12,14,15,16]].to_string(index=False))
print(audit)
print("Dimensions",len(book),len(dep),len(disc),len(reg),len(p))

