"""Runs powerlaw's two slow, random-number test files, test by test, on faults that survived the fast files.

usage: run_slow_powerlaw.py <dir with clones> <python> <out.json> <workers> <fault ids...>
"""

import sys, os, json, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from faults import FAULTS

(root, py, out, W) = sys.argv[1:5]
ids = sys.argv[5:]
env = dict(
    os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", PYTHONPATH="."
)
D = {}
for i in ["none"] + ids:
    d = D[i] = f"{root}/slow_{i}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for s in ("powerlaw", "testing"):
        shutil.copytree(f"{root}/powerlaw/{s}", f"{d}/{s}")
    if i != "none":
        f = next((f for f in FAULTS if f[0] == i))
        p = f"{d}/{f[2]}"
        s = open(p).read()
        assert s.count(f[3]) == 1
        open(p, "w").write(s.replace(f[3], f[4]))
c = subprocess.run(
    [
        py,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "--collect-only",
        "testing/test_generating_data.py",
        "testing/test_synthetic_data.py",
    ],
    cwd=D["none"],
    env=env,
    capture_output=True,
    text=True,
).stdout
T = [l for l in c.splitlines() if "::" in l and l.startswith("testing/")]


def go(j):
    (i, t) = j
    b = time.time()
    try:
        r = subprocess.run(
            ["nice", py, "-m", "pytest", "-q", "-p", "no:cacheprovider", t],
            cwd=D[i],
            env=env,
            capture_output=True,
            text=True,
            timeout=420,
        )
        rc = r.returncode
        e = [l[:160] for l in r.stdout.splitlines() if l.startswith("E ")][:2]
    except subprocess.TimeoutExpired:
        (rc, e) = ("timeout", [])
    r = dict(id=i, test=t.split("::")[-1], rc=rc, err=e, sec=round(time.time() - b))
    print(json.dumps(r), flush=True)
    return r


J = [(i, t) for t in T for i in D]
with ThreadPoolExecutor(int(W)) as e:
    json.dump(list(e.map(go, J)), open(out, "w"), indent=1)
for d in D.values():
    shutil.rmtree(d)
