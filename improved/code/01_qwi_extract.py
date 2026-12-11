"""Extract from QWI state files (sa_f_gs_n6_op_u: sex by age, all firms, state, 6-digit NAICS, private, not
seasonally adjusted) the rows needed: sex 0 (both), ownercode A05, firmage 0, firmsize 0, agegrp A00 (all ages) and
A03 (22 to 24). Keeps state, industry, year, quarter, agegrp, Emp and its status flag sEmp.

  python3 01_qwi_extract.py <folder of qwi_*_sa_f_gs_n6_op_u.csv.gz> <output .csv.gz>

Streams each file through gzip and awk (no file is decompressed to disk), four states at a time.
"""
import glob, gzip, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(src, "qwi_*_sa_f_gs_n6_op_u.csv.gz")))
hdr = gzip.open(files[0], "rt").readline().strip().split(",")
ix = {c: i + 1 for i, c in enumerate(hdr)}
keep = ["geography", "industry", "year", "quarter", "agegrp", "Emp", "sEmp"]
prog = ('BEGIN{FS=OFS=","} NR>1 && $%d=="0" && $%d=="A05" && $%d=="0" && $%d=="0" && ($%d=="A00"||$%d=="A03") '
        '&& $%d=="Q" {print %s}') % (ix["sex"], ix["ownercode"], ix["firmage"], ix["firmsize"], ix["agegrp"],
                                     ix["agegrp"], ix["periodicity"], ",".join("$%d" % ix[c] for c in keep))
tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True)
def one(f):
    p = os.path.join(tmp, os.path.basename(f).split("_")[1] + ".csv")
    with open(p, "w") as fh:
        subprocess.run(f"gzip -dc '{f}' | awk '{prog}'", shell=True, stdout=fh, check=True)
    return os.path.basename(f), sum(1 for _ in open(p))
with ThreadPoolExecutor(4) as ex:
    for name, n in ex.map(one, files):
        print(name, n, flush=True)
with gzip.open(out, "wt") as g:
    g.write(",".join(keep) + "\n")
    for p in sorted(glob.glob(os.path.join(tmp, "*.csv"))):
        g.write(open(p).read())
print("done", len(files), "files")
