"""Diagnostic: Table 1 ACS 'Original data' mean and variance under exposure variants (not used for the match)."""
import sys, subprocess, numpy as np, pandas as pd
acs = pd.read_csv(sys.argv[1], dtype=str, usecols=["OCCP", "ESR", "PWGTP"])
def stats(occf, esr=("1", "2")):
    a = acs[acs.ESR.isin(esr)]
    o = pd.read_csv(occf, dtype={"occp": str})
    m = a.merge(o, left_on="OCCP", right_on="occp", how="inner"); w = m.PWGTP.astype(float)
    mu = np.average(m.exposure, weights=w); return mu, np.average((m.exposure - mu) ** 2, weights=w), w.sum() / a.PWGTP.astype(float).sum()
for col in ["dv_rating_beta", "dv_rating_alpha", "human_rating_beta"]:
    for fill in ["minor", "none"]:
        subprocess.run(["python3", "code/02_occ_exposure.py", "inputs", "test/_occ.csv", col, fill], capture_output=True)
        print(col, fill, "mean %.4f var %.4f weight kept %.4f" % stats("test/_occ.csv"))
subprocess.run(["python3", "code/02_occ_exposure.py", "inputs", "test/_occ.csv", "dv_rating_beta", "minor"], capture_output=True)
print("beta minor, ESR 1,2,4,5: mean %.4f var %.4f kept %.4f" % stats("test/_occ.csv", ("1", "2", "4", "5")))
