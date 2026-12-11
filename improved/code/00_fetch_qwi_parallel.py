"""Fetch QWI sa_f_gs_n6_op_u files of one release for every state, four at a time, each checked against the state's
md5sum file (md5 of the decompressed stream, as tools/fetch_qwi_271.py in the census project does). Skips a file
already there with the right md5.

  python3 00_fetch_qwi_parallel.py <destination> <release, e.g. R2026Q2>
"""
import gzip, hashlib, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
dest, rel = sys.argv[1], sys.argv[2]
STATES = "ak al ar az ca co ct dc de fl ga hi ia id il in ks ky la ma md me mi mn mo ms mt nc nd ne nh nj nm nv ny oh ok or pa ri sc sd tn tx ut va vt wa wi wv wy".split()
BASE = f"https://lehd.ces.census.gov/data/qwi/{rel}"
UA = {"User-Agent": "census-sweep/1.0"}
os.makedirs(dest, exist_ok=True)
def md5_of(p):
    h = hashlib.md5()
    with gzip.open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def one(st):
    name = f"qwi_{st}_sa_f_gs_n6_op_u.csv.gz"; path = os.path.join(dest, name)
    sums = urllib.request.urlopen(urllib.request.Request(f"{BASE}/{st}/qwi_{st}.md5sum", headers=UA), timeout=120).read().decode()
    open(os.path.join(dest, f"qwi_{st}.md5sum"), "w").write(sums)
    want = next((l.split()[0] for l in sums.splitlines() if l.strip().endswith(name[:-3])), None)
    if os.path.exists(path) and md5_of(path) == want:
        return st, "already there, md5 ok"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{BASE}/{st}/{name}", headers=UA), timeout=300) as r, open(path + ".part", "wb") as f:
                for b in iter(lambda: r.read(1 << 20), b""): f.write(b)
            os.replace(path + ".part", path)
            got = md5_of(path)
            return st, f"{os.path.getsize(path)} md5 {'ok' if got == want else 'MISMATCH'}"
        except Exception as e:
            err = e
    return st, f"FAILED {err}"
with ThreadPoolExecutor(4) as ex:
    for st, msg in ex.map(one, STATES):
        print(st, msg, flush=True)
print("done")
