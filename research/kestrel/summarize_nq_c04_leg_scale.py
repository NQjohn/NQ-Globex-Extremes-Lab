"""Initial-cohort geometry only: no target or capture field is inspected."""
import json
import numpy as np
from . import nq_n01 as core


def main():
    source=core.ROOT/'data/databento/nq_c04_20261126/archive.json'
    data=json.loads(source.read_text())
    minutes=np.array([(l['b']['t']-l['a']['t'])/60 for r in data if r['day']<'2021-01-01' for l in r['legs']])
    core.save(core.ROOT/'research/kestrel/nq_c04_20261126/initial_leg_scale.json',dict(
        cohort='2017–2020 initial, no capture-based selection',leg_observations=len(minutes),
        duration_quantiles_10_50_90_minutes=np.quantile(minutes,[.1,.5,.9]).tolist(),
        fraction_strictly_under60minutes=float(np.mean(minutes<60)),
        source_sha256=core.digest(source),reads_only_day_and_leg_endpoint_times=True))
    print('initial leg geometry',len(minutes),np.quantile(minutes,[.1,.5,.9]).tolist())


if __name__=='__main__':main()
