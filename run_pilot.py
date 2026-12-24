"""Inject each fault into a copy, recompute the watched results, run the tests.

usage: run_pilot.py <dir with clones> <python> <out.json> <package> <workers> <stage: fast|slow> [ids]"""

import sys, os, json, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from faults import FAULTS

(root, py, out, pkg, W, stage) = sys.argv[1:7]
ids = sys.argv[7:]
env = dict(
    os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", PYTHONPATH="."
)
SLOW = ["testing/test_generating_data.py", "testing/test_synthetic_data.py"]
if pkg == "inequality":
    T = ["inequality", "--doctest-modules"]
else:
    allt = sorted(
        ("testing/" + f for f in os.listdir(f"{root}/powerlaw/testing") if f.startswith("test_"))
    )
    T = SLOW if stage == "slow" else [t for t in allt if t not in SLOW]


def sh(c, d, t):
    try:
        r = subprocess.run(["nice"] + c, cwd=d, env=env, capture_output=True, text=True, timeout=t)
        return (r.returncode, r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return ("timeout", "")


def go(f):
    i = f[0] if f else "none"
    d = tempfile.mkdtemp(prefix=f"m_{i}_", dir=root)
    for s in {pkg, "testing"}:
        if os.path.isdir(f"{root}/{pkg}/{s}"):
            shutil.copytree(f"{root}/{pkg}/{s}", f"{d}/{s}")
    shutil.copy(f"{root}/{pkg}/pyproject.toml", d)
    if f:
        p = f"{d}/{f[2]}"
        s = open(p).read()
        assert s.count(f[3]) == 1, i
        open(p, "w").write(s.replace(f[3], f[4]))
    t = time.time()
    h = {}
    if stage == "fast":
        (rc, o) = sh([py, f"{H}/headline_{pkg}.py"], d, 90)
        h = json.loads(o.split("JSON")[-1].splitlines()[0]) if rc == 0 else {"error": o[-300:]}
    (rc, o) = sh(
        [py, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *T],
        d,
        170 if stage == "fast" else 500,
    )
    shutil.rmtree(d)
    r = dict(
        id=i,
        rc=rc,
        fail=[l for l in o.splitlines() if l.startswith(("FAILED", "ERROR"))][:2],
        tail=o.strip().splitlines()[-1:],
        headline=h,
        sec=round(time.time() - t),
    )
    print(i, rc, r["fail"][:1], r["sec"], flush=True)
    return r


L = (
    [None] + [f for f in FAULTS if f[1] == pkg]
    if not ids
    else [f for f in FAULTS if f[0] in ids] + ([None] if "none" in ids else [])
)
with ThreadPoolExecutor(int(W)) as e:
    json.dump(list(e.map(go, L)), open(out, "w"), indent=1)
