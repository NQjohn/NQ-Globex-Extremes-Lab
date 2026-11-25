"""Fixed rolling control versus expanding CLOSED history under the same model."""
import numpy as np
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.extension_distributions import target_pairs,states


class HistoryPolicyRectangle(SmoothRectangle):
    def __init__(self,columns,policy):
        if policy not in ('rolling','expanding'):raise ValueError('Unknown frozen history policy')
        super().__init__(columns,'scott');self.policy=policy;self.history_fit=None

    def forecast(self,history,current,width_model):
        # Guard the ENTIRE supplied history before any rolling truncation.
        JointDensityDistribution.check_history(history,current,60)
        if any(a['end']>b['end'] for a,b in zip(history,history[1:])):raise ValueError('Unordered closed history')
        selected=history[-504:] if self.policy=='rolling' else history
        result=super().forecast(selected,current,width_model)
        m=result['metadata'];fit=m['model_fit_cutoff']
        if fit is not None and (self.history_fit is None or self.history_fit['cutoff']!=fit):
            self.history_fit=dict(cutoff=fit,earliest=min(p['end'] for p in selected))
        climatology=(np.bincount(states(target_pairs(selected)),minlength=4)+1)/(len(selected)+4)
        return {**result,'metadata':{**m,'history_policy':self.policy,
            'history_available_rows':len(history),'history_selected_rows':len(selected),
            'history_selected_earliest_end':min(p['end'] for p in selected),
            'history_selected_latest_end':max(p['end'] for p in selected),
            'history_fit_earliest_end':self.history_fit['earliest'] if fit is not None else None,
            # Runner otherwise uses ALL supplied history even for the rolling
            # control; explicitly preserve its original504-session reference.
            'state_climatology':climatology.tolist()}}
