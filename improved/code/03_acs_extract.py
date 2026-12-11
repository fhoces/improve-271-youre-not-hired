"""Extract from the ACS 2015-2019 5-year PUMS person file (csv_pus.zip) the columns used: ST, INDP, OCCP, ESR, AGEP, COW,
PWGTP, persons with an industry code (INDP present). Reads the four CSVs inside the zip in chunks.

  python3 03_acs_extract.py <csv_pus.zip> <out .parquet or .csv.gz>
"""
import sys, zipfile, pandas as pd
z = zipfile.ZipFile(sys.argv[1]); out = sys.argv[2]
parts = []
for n in sorted(x for x in z.namelist() if x.endswith(".csv")):
    k = 0
    for ch in pd.read_csv(z.open(n), usecols=["ST", "INDP", "OCCP", "ESR", "AGEP", "PWGTP", "COW"], dtype=str, chunksize=1_000_000):
        ch = ch[ch.INDP.notna() & ch.ESR.notna()]
        parts.append(ch); k += len(ch)
    print(n, k, flush=True)
d = pd.concat(parts)
d.to_csv(out, index=False, compression="gzip")
print("rows", len(d))
