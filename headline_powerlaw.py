import json, warnings

warnings.filterwarnings("ignore")
import numpy as np, powerlaw, os
from powerlaw.statistics import pdf

D = os.path.join(os.path.dirname(powerlaw.__file__), "reference_data")
o = {}


def run(name, discrete, **k):
    x = np.genfromtxt(f"{D}/{name}.txt")
    x = x[x > 0]
    if k.pop("scale", 0):
        x = x / 1000000.0
    f = powerlaw.Fit(x, discrete=discrete, verbose=0, **k)
    o[name + "_alpha"] = f.power_law.alpha
    o[name + "_xmin"] = f.xmin
    o[name + "_tail"] = f.n_tail
    for a in ("lognormal", "truncated_power_law"):
        (R, p) = f.distribution_compare("power_law", a)
        o[f"{name}_{a}_R"] = R
        o[f"{name}_{a}_p"] = p
    (b, c) = f.ccdf()
    o[name + "_ccdf_mid"] = c[len(c) // 2]


run("blackouts", False)
run("terrorism", True, estimate_discrete=True)
x = np.genfromtxt(f"{D}/blackouts.txt")
f = powerlaw.Fit(x, xmax=1000000.0, verbose=0)
o["capped_tail"] = f.n_tail
(e, h) = pdf(x / 1000000.0)
o["pdf_first_bin"] = h[0]
print("JSON" + json.dumps({k: float(v) for (k, v) in o.items()}))
