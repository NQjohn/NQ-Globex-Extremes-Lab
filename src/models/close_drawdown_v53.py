"""Matched full-current-prefix close excursions on unchanged original022 Scott."""
import math
from datetime import timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from src.features.close_drawdown_v53 import COLUMNS
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

NY = ZoneInfo('America/New_York')


def check_close_drawdown(row):
    cut = pd.Timestamp(row['cutoff'])
    if row['session'] >= '2025-01-01' or (cut.tzinfo is not None and cut.tz_convert(NY).year >= 2025):
        raise ValueError('Final reserve is closed')
    if cut.tzinfo is None or pd.isna(cut) or row['mode'] != 'midnight':
        raise ValueError('Aware midnight-only close drawdown context required')
    local = cut.tz_convert(NY)
    if local.time().isoformat() != '00:00:00' or row['session'] != local.date().isoformat():
        raise ValueError('Midnight NY session/cutoff required')
    f = row['features']; flag, dd, du = (f.get(k) for k in COLUMNS)
    if flag not in (0., 1.):
        raise ValueError('Binary close drawdown availability required')
    stamps = {}
    for suffix in ('source_latest','available_at','grid_start','grid_end'):
        raw = row.get('close_drawdown_'+suffix)
        if raw is not None:
            stamp = pd.Timestamp(raw)
            if pd.isna(stamp) or stamp.tzinfo is None or stamp > cut:
                raise ValueError('Future or invalid close drawdown provenance')
            stamps[suffix] = stamp
    contract = row.get('close_drawdown_contract')
    if contract is not None and contract != row.get('contract'):
        raise ValueError('Close drawdown selected-contract mismatch')
    if flag == 0:
        if dd is not None or du is not None:
            raise ValueError('Unavailable close excursions must remain missing')
        return
    if any(v is None or isinstance(v, bool) or not math.isfinite(v) or v < 0 for v in (dd, du)):
        raise ValueError('Finite nonnegative close excursion ATR multiples required')
    atr = row.get('atr')
    if atr is None or not math.isfinite(atr) or atr <= 0:
        raise ValueError('Finite positive original closed-session ATR required')
    if contract is None or not isinstance(contract,str) or not contract:
        raise ValueError('Same-row outright contract required')
    if (row.get('close_drawdown_grid_complete') is not True
            or type(row.get('close_drawdown_bar_count')) is not int
            or row['close_drawdown_bar_count'] != 72):
        raise ValueError('Complete72-bar current prefix grid required')
    start = local-timedelta(hours=6)
    end = cut-timedelta(minutes=5)
    if (set(stamps) != {'source_latest','available_at','grid_start','grid_end'}
            or stamps['source_latest'] != cut or stamps['available_at'] != cut
            or stamps['grid_start'] != start or stamps['grid_end'] != end):
        raise ValueError('Current18:00-00:00 closed five-minute grid provenance required')


class CloseDrawdownRectangle(SmoothRectangle):
    def __init__(self, columns, kind):
        if kind not in ('baseline','blank','quality','values'):
            raise ValueError('Unknown close drawdown context')
        selected = [c for c in columns if c not in COLUMNS] if kind == 'baseline' else columns
        super().__init__(selected,'scott')
        self.kind = kind

    def mask(self,row):
        f = dict(row['features'])
        if self.kind in ('baseline','blank'):
            for key in COLUMNS:
                f[key] = None
        elif self.kind == 'quality':
            for key in COLUMNS[1:]:
                if f.get(key) is not None:
                    f[key] = 0.
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for row in [*history,current]:
            check_close_drawdown(row)
        result = super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],
            'close_drawdown_mode':self.kind,'close_drawdown_uses_intrabar_order':False,
            'close_drawdown_historical_receipts_certified':False}}
