"""Check the timing of the repeat outcome and refit with QR, without changing the historical extract."""
import os
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency

os.chdir(Path(__file__).resolve().parents[1])
folder = Path("data/processed")
orders = pd.read_csv(folder / "orders.csv", parse_dates=["Date", "Ship"], float_precision="round_trip")
orders = orders.sort_values(["Customer", "Date", "Order"])
first = orders.drop_duplicates("Customer").copy()
window = pd.Timedelta(days=180)
cutoff = pd.Timestamp("2017-10-01")
first = first[first.Date + window < cutoff].copy()
later = orders[["Customer", "Date", "Order"]].merge(
    first[["Customer", "Date", "Ship", "Order"]], on="Customer", suffixes=["_later", ""], validate="many_to_one")
later = later[later.Order_later != later.Order]
prior = later.loc[later.Date_later <= later.Ship, "Customer"].nunique()
print("Buyers with subsequent order by first ship timestamp", prior)
assert prior == 47
def outcome(data, start):
    accepted = (later.Date_later > later[start]) & (later.Date_later <= later[start] + window)
    return data.Customer.isin(later.loc[accepted,"Customer"]).astype(int).values

def estimate(data, start, include_late, name):
    y = outcome(data,start)
    columns = {"Intercept": np.ones(len(data))}
    if include_late:
        columns["Late"] = data.Late
    columns.update(Hundreds=data.Revenue / 100, TenPts=data.Effective * 10,
                   Corp=data.Segment.eq("Corporate").astype(int),
                   Home=data.Segment.eq("Home Office").astype(int),
                   Trend=(data.Date - pd.Timestamp("2015-01-01")).dt.days / 365.25)
    X = np.column_stack(list(columns.values()))
    Q, R = np.linalg.qr(X, mode="reduced")
    beta = np.linalg.solve(R, Q.T @ y)
    e = y - X @ beta
    h = (Q**2).sum(axis=1)
    robust = np.linalg.solve(R, Q.T * (e/(1-h)))
    se = np.sqrt((robust**2).sum(axis=1))
    r2 = 1 - e @ e / np.sum((y-y.mean())**2)
    adj = 1 - (1-r2)*(len(y)-1)/(len(y)-len(beta))
    cross = pd.crosstab(data.Late, y).reindex(index=[1,0],columns=[1,0])
    stat,p,_,_ = chi2_contingency(cross,correction=False)
    print(name, len(y), "R2", r2, "Adjusted", adj, "p", p, "Late / other", cross.values.tolist())
    return pd.DataFrame(dict(Model=name, N=len(y), Term=list(columns), Beta=beta, HC3=se,
                             Low=beta-1.96*se, High=beta+1.96*se, R2=r2, Adjusted=adj))

history = estimate(first, "Date", True, "Retrospective")
ref = pd.read_csv(folder / "regression.csv")
assert history.Term.tolist() == ref.Term.tolist()
for c in ["Beta","HC3","Low","High"]:
    np.testing.assert_allclose(history[c], ref[c],rtol=1e-9,atol=1e-12)
checkout = estimate(first,"Date",False,"At order placement")
# Starts after recorded shipping, even if another purchase preceded shipment.
eligible = first[first.Ship + window < cutoff]
shipping = estimate(eligible,"Ship",True,"After shipping")
pd.concat([history, checkout, shipping], ignore_index=True).to_csv(folder / "timing_sensitivity.csv", index=False)

