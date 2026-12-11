"""Industry-state exposure from ACS 2015-2019 PUMS, carried to QWI 6-digit NAICS 2022 by state (paper footnote 1).

  python3 04_industry_exposure.py <acs persons csv.gz> <occ_exposure.csv> <inputs folder> <qwi extract csv.gz> <out folder> [ESR set]

Steps
1. Employed persons (ESR in the set, default 1,2: civilian employed; choice C4) with an occupation value.
   Table 1 "Original data": PWGTP-weighted mean and variance of person exposure.
2. Exposure of each 2017 Census industry (INDP) by state: PWGTP-weighted mean. Table 1 "ACS occupation to
   industry-state": variance when each person takes the cell mean.
3. 2017 to 2022 Census industry codes (sheet "2022 Ind Code Changes"): codes not listed keep their number; a 2017
   code listed with several 2022 codes sends its employment in equal parts to each (choice C5, the paper's weights
   rest on an unstated fraction). 2022 code exposure by state = employment-weighted mean of its 2017 sources.
4. 2022 Census industry to NAICS 2022 (sheet "2022 Census Ind Code List"): each QWI 6-digit NAICS takes the census
   code whose NAICS token is its longest prefix ("exc." parts are then handled by the longer token elsewhere);
   several census codes on the same token: employment-weighted mean (choice C6). "Part of" tokens (the "not
   specified" codes) are used only when nothing else matches. A NAICS-state cell whose census industry has no ACS
   employed person in that state takes the national value of that industry (choice C7).
Writes out/naics_state_exposure.csv (geography, industry, exposure, source) and prints the Table 1 checks.
"""
import re, sys, numpy as np, pandas as pd
acs_f, occ_f, inp, qwi_f, outd = sys.argv[1:6]
esr = set((sys.argv[6] if len(sys.argv) > 6 else "1,2").split(","))
def wstats(x, w):
    m = np.average(x, weights=w); return m, np.average((x - m) ** 2, weights=w)
a = pd.read_csv(acs_f, dtype=str)
a = a[a.ESR.isin(esr)].copy()
a["w"] = a.PWGTP.astype(float)
occ = pd.read_csv(occ_f, dtype={"occp": str})
a = a.merge(occ[["occp", "exposure"]], left_on="OCCP", right_on="occp", how="left")
lost = a.exposure.isna()
print(f"employed persons {len(a):,}; weight without an occupation value {a.w[lost].sum()/a.w.sum():.4%}")
a = a[~lost]
m0, v0 = wstats(a.exposure, a.w)
T1 = [("Table 1 ACS original mean", round(m0, 4), 0.3419), ("Table 1 ACS original variance", round(v0, 4), 0.0447)]
print(f"TABLE1 ACS original data: mean {m0:.4f} (paper 0.3419) variance {v0:.4f} (paper 0.0447)")
a["ST"] = a.ST.astype(int); a["INDP"] = a.INDP.str.zfill(4)
cell = a.groupby(["ST", "INDP"]).apply(lambda g: pd.Series({"w": g.w.sum(), "e": np.average(g.exposure, weights=g.w)})).reset_index()
nat = a.groupby("INDP").apply(lambda g: pd.Series({"w": g.w.sum(), "e": np.average(g.exposure, weights=g.w)})).reset_index()
m1, v1 = wstats(cell.e, cell.w)
T1 += [("Table 1 ACS industry-state mean", round(m1, 4), 0.3419), ("Table 1 ACS industry-state variance", round(v1, 4), 0.0148)]
pd.DataFrame(T1, columns=["check", "ours", "paper"]).to_csv(f"{outd}/table1_acs.tsv", sep="\t", index=False)
print(f"TABLE1 ACS industry-state: mean {m1:.4f} (paper 0.3419) variance {v1:.4f} (paper 0.0148)")
X = f"{inp}/2022-Census-Industry-Code-List-with-Crosswalk.xlsx"
ch = pd.read_excel(X, sheet_name="2022 Ind Code Changes", header=None, skiprows=3, dtype=str)[[0, 2]]
ch[0] = ch[0].ffill().str.replace(r"\.0$", "", regex=True).str.zfill(4)
ch = ch.dropna(subset=[2]); ch[2] = ch[2].str.strip().str.zfill(4)
ch = ch.drop_duplicates()
ch["share"] = 1 / ch.groupby(0)[2].transform("count")
lst = pd.read_excel(X, sheet_name="2022 Census Ind Code List ", header=None, skiprows=4, dtype=str)
lst = lst[lst[3].astype(str).str.fullmatch(r"\d{4}")][[3, 4]].rename(columns={3: "ind22", 4: "naics"})
codes22 = set(lst.ind22)
def to22(df):
    df = df.copy()
    m = df.merge(ch.rename(columns={0: "INDP", 2: "ind22"}), on="INDP", how="left")
    m["ind22"] = m.ind22.fillna(m.INDP); m["share"] = m.share.fillna(1.0)
    m["w"] = m.w * m.share
    return m
c22 = to22(cell); n22 = to22(nat)
print("2017 codes in ACS not found among 2022 codes after the change list:",
      sorted(set(c22.ind22) - codes22))
def agg(m, keys):
    return m.groupby(keys).apply(lambda g: pd.Series({"w": g.w.sum(), "e": np.average(g.e, weights=g.w)})).reset_index()
s22 = agg(c22, ["ST", "ind22"]); t22 = agg(n22, ["ind22"])
tok = []
for k, s in zip(lst.ind22, lst.naics.astype(str)):
    part = "part of" in s.lower()
    main = re.split(r"exc\.", s, flags=re.I)[0]
    for t in re.findall(r"\d{2,6}", main):
        tok.append((k, t, part))
tok = pd.DataFrame(tok, columns=["ind22", "tok", "part"])
q = pd.read_csv(qwi_f, dtype={"industry": str})
naics = sorted(q.industry.unique())
nw = t22.set_index("ind22").w
rows = []
for n in naics:
    for part in (False, True):
        c = tok[(~tok.part if not part else tok.part) & tok.tok.map(lambda t: n.startswith(t))]
        if len(c):
            L = c.tok.str.len().max(); ks = sorted(set(c[c.tok.str.len() == L].ind22))
            rows += [(n, k, "part" if part else "token") for k in ks]; break
    else:
        rows.append((n, None, "none"))
link = pd.DataFrame(rows, columns=["industry", "ind22", "how"])
print("QWI NAICS codes:", len(naics), "linked by token", link[link.how == "token"].industry.nunique(),
      "by a 'Part of' code", link[link.how == "part"].industry.nunique(), "not linked",
      link[link.how == "none"].industry.nunique(), " ".join(link[link.how == "none"].industry))
geos = sorted(q.geography.unique())
st = s22.set_index(["ST", "ind22"])
out = []
for g in geos:
    for n, grp in link.dropna(subset=["ind22"]).groupby("industry"):
        es, ws, src = [], [], "state"
        for k in grp.ind22:
            if (g, k) in st.index:
                es.append(st.loc[(g, k), "e"]); ws.append(st.loc[(g, k), "w"])
        if not es:
            src = "national"
            for k in grp.ind22:
                if k in t22.ind22.values:
                    r = t22[t22.ind22 == k].iloc[0]; es.append(r.e); ws.append(r.w)
        if es:
            out.append((g, n, float(np.average(es, weights=ws)), src))
o = pd.DataFrame(out, columns=["geography", "industry", "exposure", "source"])
o.to_csv(f"{outd}/naics_state_exposure.csv", index=False)
print("NAICS-state cells with exposure:", len(o), "from the state cell:", (o.source == "state").sum(),
      "national fallback:", (o.source == "national").sum())
