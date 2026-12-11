"""Quintiles, the Figure 3 tabulation and the Figure 6 event study (equation 1), from the QWI extract and the
NAICS-state exposure.

  python3 05_quintiles_event_study.py <qwi extract csv.gz> <naics_state_exposure.csv> <out folder> [switches]

Switches (key=value):
  states=through|all|<file>  through (default): states whose published ages 22-24 Emp reaches the end quarter in
                       this release (the slides: "45 states with data through 2025q2"; choice C8); all: every state;
                       a file name: one state FIPS code per line.
  start=YYYYqQ         first quarter of the regression sample (default 2007q4, the first point of Figure 6 read off the axis; choice C9).
  end=2025q2           last quarter (the paper's last period).
  weights=none|emp22   regression weights (default none; choice C10).
  tag=<name>           suffix of the output files.
Cells: NAICS 6-digit by state. Emp of ages 22-24 (agegrp A03) enters in logs; a quarter with Emp missing,
suppressed (status flag not 1) or zero is dropped (choice C11). Quintiles: cells sorted by exposure, cut where the
cumulative share of all-ages (A00) Emp summed over 2022q1 to 2022q4 crosses 0.2, 0.4, 0.6 and 0.8; a cell goes to the
quintile that holds the midpoint of its share (choice C12).
Equation 1: y = cell FE + period FE + sum_t beta_t top_quintile, reference 2022q4. Estimated by the equivalent split:
with period-specific effects for both groups, beta_t = gamma_t(top) - gamma_t(other), each from a two-way
fixed-effect fit of its own group (alternating projections, exact at convergence).
"""
import sys, numpy as np, pandas as pd
qf, ef, outd = sys.argv[1:4]
opt = dict(states="through", start="2007q4", end="2025q2", weights="none", tag="")
opt.update(dict(a.split("=", 1) for a in sys.argv[4:]))
RES = []
def rec(k, ours, paper=""): RES.append((k, ours, paper))
def qn(s): return int(s[:4]) * 4 + int(s[-1]) - 1
q = pd.read_csv(qf, dtype={"industry": str})
q = q[q.industry != "00"]                       # the all-industries total row of each state
q["t"] = q.year * 4 + q.quarter - 1
pub = q[(q.agegrp == "A03") & (q.sEmp == 1) & (q.Emp > 0)]
last = pub.groupby("geography").t.max().sort_values()   # before cutting at the end quarter
q = q[q.t <= qn(opt["end"])]
e = pd.read_csv(ef, dtype={"industry": str})
y = q[q.agegrp == "A03"]
if opt["states"] == "through":
    keep = set(last.index[last >= qn(opt["end"])])
elif opt["states"] == "all":
    keep = set(last.index)
else:
    keep = {int(x) for x in open(opt["states"]).read().split()}
dropped = sorted(set(last.index) - keep)
lastq = {g: f"{t//4}q{t%4+1}" for g, t in last.items()}
print("states", len(keep), "dropped", dropped, "their last quarter", [lastq[g] for g in dropped])
rec("states kept", len(keep), 45); rec("states dropped (FIPS:last quarter)", " ".join(f"{g}:{lastq[g]}" for g in dropped))
q = q[q.geography.isin(keep)]
a22 = q[(q.agegrp == "A00") & (q.year == 2022)].groupby(["geography", "industry"]).Emp.sum().rename("w22").reset_index()
c = a22.merge(e[["geography", "industry", "exposure"]], on=["geography", "industry"], how="left")
print("cells with 2022 all-ages Emp:", len(c), "without exposure:", c.exposure.isna().sum(),
      f"(their 2022 Emp share {c.w22[c.exposure.isna()].sum()/c.w22.sum():.4%})")
c = c.dropna(subset=["exposure"]).sort_values(["exposure", "geography", "industry"])
c = c[c.w22 > 0]
cum = c.w22.cumsum() / c.w22.sum(); mid = cum - c.w22 / c.w22.sum() / 2
c["quint"] = np.minimum((mid * 5).astype(int) + 1, 5)
thr = c.groupby("quint").exposure.min()
print("quintile lower bounds:", " ".join(f"{x:.4f}" for x in thr))
# Table 1 QWI row: exposure weighted by all-ages Emp 2015-2019
a1519 = q[(q.agegrp == "A00") & q.year.between(2015, 2019)].groupby(["geography", "industry"]).Emp.sum().rename("w").reset_index()
t1 = a1519.merge(e, on=["geography", "industry"])
m = np.average(t1.exposure, weights=t1.w); v = np.average((t1.exposure - m) ** 2, weights=t1.w)
rec("Table 1 QWI NAICS6-state mean", round(m, 4), 0.3482); rec("Table 1 QWI NAICS6-state variance", round(v, 4), 0.0150)
print(f"TABLE1 QWI NAICS6-state (2015-2019 all-ages Emp weights): mean {m:.4f} (paper 0.3482) variance {v:.4f} (paper 0.0150)")
y = q[q.agegrp == "A03"].merge(c[["geography", "industry", "quint", "w22"]], on=["geography", "industry"])
ref = qn("2022q4")
tot = y[y.t == ref].Emp.sum(); top = y[(y.t == ref) & (y.quint == 5)].Emp.sum()
rec("Fig 3 ages 22-24 Emp 2022q4 (million)", round(tot/1e6, 3), 6.55); rec("Fig 3 top quintile Emp 2022q4 (million)", round(top/1e6, 3), 1.04); rec("Fig 3 top-quintile share", round(top/tot, 4), 0.159)
print(f"FIG3 ages 22-24 Emp 2022q4: {tot/1e6:.3f} million (paper 6.55), top quintile {top/1e6:.3f} million (paper 1.04), share {top/tot:.1%} (paper 15.9%)")
idx = y[y.quint == 5].groupby("t").Emp.sum()
rec("Fig 3 top quintile 2025q2/2022q4 - 1", round(idx[qn("2025q2")]/idx[ref]-1, 4), -0.152); rec("Fig 3 top quintile jobs change", int(idx[qn("2025q2")]-idx[ref]), -159000)
print(f"FIG3 top-quintile ages 22-24 Emp, 2025q2 against 2022q4: {idx[qn('2025q2')]/idx[ref]-1:+.1%} (paper -15.2%), jobs {idx[qn('2025q2')]-idx[ref]:+,.0f} (paper -159,000)")
byq = y[y.t == ref].groupby("quint").Emp.sum(); byq2 = y[y.t == qn("2025q2")].groupby("quint").Emp.sum()
print("FIG3 all quintiles, 2025q2/2022q4 - 1:", " ".join(f"Q{k} {byq2[k]/byq[k]-1:+.1%}" for k in byq.index))
y["sector"] = y.industry.str[:2]
sh = y[(y.t == ref) & (y.quint == 5)].groupby("sector").Emp.sum() / top
[rec(f"Table 2 share of top-quintile Emp, sector {k}", round(sh.get(k, 0), 4), pv) for k, pv in [("54", 0.400), ("52", 0.203), ("55", 0.094), ("51", 0.088), ("42", 0.073)]]
print("TABLE2 share of top-quintile ages 22-24 Emp, 2022q4: 54 {:.1%} (paper 40.0%), 52 {:.1%} (paper 20.3%), 55 {:.1%} (paper 9.4%), 51 {:.1%} (paper 8.8%), 42 {:.1%} (paper 7.3%)".format(*[sh.get(k, 0) for k in ["54", "52", "55", "51", "42"]]))
# regression sample
r = y[(y.sEmp == 1) & (y.Emp > 0) & (y.t >= qn(opt["start"]))].copy()
r["ly"] = np.log(r.Emp); r["cell"] = r.geography.astype(str) + "_" + r.industry
r["w"] = r.w22 if opt["weights"] == "emp22" else 1.0
rec("regression cell-quarters", len(r)); rec("regression cells", r.cell.nunique())
print(f"regression sample: {len(r):,} cell-quarters, {r.cell.nunique():,} cells, quarters {r.t.min()//4}q{r.t.min()%4+1} to {r.t.max()//4}q{r.t.max()%4+1}")
def twfe_period_effects(d):
    """Period effects of y = cell FE + period FE (weighted), by alternating projections; returns gamma_t."""
    yv = d.ly.values.copy(); w = d.w.values
    ci = pd.factorize(d.cell)[0]; ti = pd.factorize(d.t, sort=True)[0]; tl = np.sort(d.t.unique())
    a = np.zeros(ci.max() + 1); g = np.zeros(ti.max() + 1)
    sw_c = np.bincount(ci, w); sw_t = np.bincount(ti, w)
    for it in range(5000):
        a = np.bincount(ci, w * (yv - g[ti])) / sw_c
        gn = np.bincount(ti, w * (yv - a[ci])) / sw_t
        if np.max(np.abs(gn - g)) < 1e-11:
            g = gn; break
        g = gn
    return pd.Series(g, index=tl), it
gt, i1 = twfe_period_effects(r[r.quint == 5]); go, i2 = twfe_period_effects(r[r.quint != 5])
b = (gt - go).dropna(); b = b - b[ref]
print("alternating projections iterations:", i1, i2)
lab = [f"{t//4}q{t%4+1}" for t in b.index]
pd.DataFrame({"quarter": lab, "beta": b.values}).to_csv(f"{outd}/event_study{opt['tag']}.csv", index=False)
last4 = b[[qn(s) for s in ["2024q3", "2024q4", "2025q1", "2025q2"]]].mean()
pre4 = b[[qn(s) for s in ["2022q1", "2022q2", "2022q3", "2022q4"]]].mean()
first4 = b[[qn(s) for s in ["2023q1", "2023q2", "2023q3", "2023q4"]]].mean()
main = last4 - pre4
rec("MAIN last four minus four to 2022q4", round(main, 4), -0.124); rec("MAIN exp(b)", round(float(np.exp(main)), 4), round(float(np.exp(-0.124)), 4)); rec("MAIN within 4 percent in levels (0.848 to 0.919)", bool(abs(np.exp(main)/np.exp(-0.124)-1) <= 0.04))
print(f"MAIN last four quarters minus four to 2022q4: {main:.4f} (paper -0.124); exp(b) {np.exp(main):.4f} (paper exp(-0.124) = {np.exp(-0.124):.4f})")
print(f"DIAG 2025q2 alone: {b[qn('2025q2')]:.4f} (paper -0.134); first four post quarters minus pre four: {first4-pre4:.4f} (paper -0.042)")
rec("2025q2 alone", round(b[qn("2025q2")], 4), -0.134); rec("first four post minus pre four", round(first4-pre4, 4), -0.042)
pd.DataFrame(RES, columns=["check", "ours", "paper"]).to_csv(f"{outd}/results{opt['tag']}.tsv", sep="\t", index=False)
