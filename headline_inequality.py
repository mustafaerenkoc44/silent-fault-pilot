import json, warnings

warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, libpysal
from libpysal.graph import Graph
from inequality.gini import Gini, Gini_Spatial
from inequality.theil import TheilD, TheilDSim
from inequality.atkinson import atkinson
from inequality.wolfson import wolfson
from inequality.palma import palma
from inequality.polarization import S
from inequality.schutz import Schutz

f = libpysal.io.open(libpysal.examples.get_path("mexico.csv"))
y = np.array(f.by_col["pcgdp2000"], float)
r = np.array(f.by_col["hanson98"])
df = pd.DataFrame({"y": y})
g = Graph.build_block_contiguity(pd.Series(r, index=df.index))
o = {}
o["gini"] = Gini(y).g
np.random.seed(1)
s = Gini_Spatial(y, g, permutations=999)
o.update(wcg_share=s.wcg_share, spatial_polarization=s.polarization, spatial_p=s.p_sim)
d = TheilD(y, r)
o.update(theil=float(np.ravel(d.T)[0]), theil_between=float(np.ravel(d.bg)[0]))
np.random.seed(1)
o["theil_p"] = float(np.ravel(TheilDSim(y, r, 999).bg_pvalue)[0])
o.update(
    atkinson=atkinson(y, 0.5),
    wolfson=float(wolfson(y)),
    palma=float(palma(y)),
    schutz=float(Schutz(df, "y").distance),
)
p = S(df, g, "y", permutations=999, seed=1, verbose=False)
o.update(S=float(p.statistic_), S_p=float(p.p_value))
print("JSON" + json.dumps({k: float(v) for (k, v) in o.items()}))
