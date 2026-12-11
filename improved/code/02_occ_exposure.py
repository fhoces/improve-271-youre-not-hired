"""Occupation exposure in 2018 Census occupation codes (the codes of ACS OCCP in the 2015-2019 PUMS).

  python3 02_occ_exposure.py <inputs folder> <out csv>

From occ_level.csv of Eloundou et al. (O*NET-SOC 8-digit codes, column dv_rating_beta = "GPT-4 beta"):
1. 6-digit SOC = first 7 characters; value = unweighted mean over the O*NET codes in it (choice C1).
2. Each 6-digit SOC goes to the 2018 Census occupation code whose SOC pattern matches it most specifically:
   an exact code; else a pattern with X (15-12XX) or a trailing 0 of an aggregate (11-2030) read as a prefix.
3. Census code value = unweighted mean over its SOC codes (choice C2).
Writes occp, exposure, n_soc.
"""
import re, sys, pandas as pd
inp, out = sys.argv[1], sys.argv[2]
col = sys.argv[3] if len(sys.argv) > 3 else "dv_rating_beta"
o = pd.read_csv(f"{inp}/occ_level.csv")
o["soc"] = o["O*NET-SOC Code"].str[:7]
soc = o.groupby("soc")[col].mean()
c = pd.read_excel(f"{inp}/2018-occupation-code-list-and-crosswalk.xlsx", sheet_name="2018 Census Occ Code List",
                  header=None, dtype=str)
c = c[c[2].astype(str).str.fullmatch(r"\d{4}")][[2, 3]].rename(columns={2: "occp", 3: "socpat"})
c["socpat"] = c["socpat"].str.strip()
pats = []
for occp, p in zip(c.occp, c.socpat):
    for q in re.split(r"[,;]\s*", p):
        q = q.strip()
        if not re.fullmatch(r"\d\d-[\dX]{4}", q):
            continue
        if "X" in q:
            pre = q.split("X")[0]
        else:
            pre = q.rstrip("0") if q.endswith("0") else q
            if len(pre) < 6:          # 11-1000 style: too broad, use as prefix all the same
                pre = pre
        pats.append((occp, q, pre, q == pre or not ("X" in q or q.endswith("0"))))
rows = []
for s, v in soc.items():
    exact = [p for p in pats if p[1] == s]
    if exact:
        rows.append((exact[0][0], s, v, "exact")); continue
    cand = [p for p in pats if s.startswith(p[2]) and ("X" in p[1] or p[1].endswith("0"))]
    if cand:
        best = max(len(p[2]) for p in cand)
        cs = sorted({p[0] for p in cand if len(p[2]) == best})
        for k in cs:
            rows.append((k, s, v / 1.0, "prefix"))
    else:
        rows.append((None, s, v, "none"))
m = pd.DataFrame(rows, columns=["occp", "soc", "exposure", "how"])
print("SOC codes:", len(soc), "matched exact", (m.how == "exact").sum(), "prefix", (m.how == "prefix").sum(),
      "unmatched", (m.how == "none").sum())
print("unmatched SOC:", " ".join(m[m.how == "none"].soc))
res = m.dropna(subset=["occp"]).groupby("occp").agg(exposure=("exposure", "mean"), n_soc=("soc", "nunique")).reset_index()
miss = sorted(set(c.occp) - set(res.occp))
# Choice C3: a Census code with no rated SOC ("all other" codes, X-XX99, which O*NET does not rate) gets the mean of
# the rated SOC codes in its SOC minor group (first 4 characters, e.g. 19-1), when FILL is "minor"; else no value.
fill = sys.argv[4] if len(sys.argv) > 4 else "minor"
if fill == "minor":
    add = []
    for k in miss:
        p = c.loc[c.occp == k, "socpat"].iloc[0]
        pre = p[:4]
        vals = soc[[s.startswith(pre) for s in soc.index]]
        if len(vals) and re.fullmatch(r"\d\d-[\dX]{4}", p):
            add.append((k, vals.mean(), 0))
    res = pd.concat([res, pd.DataFrame(add, columns=["occp", "exposure", "n_soc"])])
    print("filled from the minor group:", len(add))
print("Census codes:", c.occp.nunique(), "with a value", len(res), "without:", " ".join(miss))
res.to_csv(out, index=False)
