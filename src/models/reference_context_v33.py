"""Fixed archived Quant/Kestrel input addition with dimension-matched control."""
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.joint_density_v9 import JointDensityDistribution


def reference_key(key):return key.startswith(('quant_','kestrel_'))


class ReferenceContextRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','references'):raise ValueError('Unknown frozen reference context')
        super().__init__([c for c in columns if not reference_key(c)] if kind=='baseline' else columns,'scott')
        self.kind=kind

    def mask(self,row):
        if self.kind=='references':return row
        f={k:(None if reference_key(k) else v) for k,v in row['features'].items()}
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        return {**result,'metadata':{**result['metadata'],'reference_context':self.kind,
            'reference_input_policy':'archived_Quant1m_Kestrel_native5s15s_v4',
            'manual_lit_or_josh_included':False}}
