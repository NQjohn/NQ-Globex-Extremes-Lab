"""Matched cross-asset context/availability controls, fixed before scores."""
from src.models.smooth_rectangle_v12 import SmoothRectangle


def is_cross(k):return k.startswith(('cross_eurusd_','cross_xauusd_'))


class CrossAssetRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','availability','prices'):raise ValueError('Unknown frozen context control')
        self.kind=kind
        columns=[c for c in columns if not c.startswith('cross_ger40_')]
        super().__init__([c for c in columns if not is_cross(c)] if kind=='baseline' else columns,'scott')

    def mask(self,p):
        f=dict(p['features'])
        for key in f:
            if is_cross(key) and (self.kind in ('baseline','blank') or
                (self.kind=='availability' and not key.endswith(('coverage_360','staleness_minutes')))):
                f[key]=None
        return {**p,'features':f}

    def forecast(self,history,current,width_model):
        p=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**p,'metadata':{**p['metadata'],'cross_context_kind':self.kind}}
