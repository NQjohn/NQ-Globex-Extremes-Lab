"""Frozen honest conditional densities; all support labels predate publication."""
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from lightgbm import LGBMRegressor
from src.models.indicator_research import matrix, median_values, impute
from src.models.extension_distributions import target_pairs, states, extension_neighbors


PARAMS = dict(seed=271828, trees=128, depth=6, leaf=20,
              boosting_iterations=120, learning_rate=.04, calibration_fraction=1/3)


class HonestDensity:
    def __init__(self, columns, kind, scale):
        if kind not in ('honest', 'transport') or scale not in ('atr', 'points', 'sqrt_points'):
            raise ValueError('Unknown frozen method')
        self.columns=columns; self.kind=kind; self.scale=scale; self.month=None

    def encode(self, rows):
        y=target_pairs(rows)
        if self.scale!='atr': y=y*np.asarray([p['atr'] for p in rows])[:,None]
        return np.sqrt(y) if self.scale=='sqrt_points' else np.log1p(y)

    def decode(self, z, current):
        y=np.maximum(z,0)**2 if self.scale=='sqrt_points' else np.expm1(np.maximum(z,0))
        return y if self.scale=='atr' else y/current['atr']

    def samples(self, history, current, min_train=60):
        if current['mode']!='midnight': raise ValueError('Midnight only')
        if any(p['end']>current['cutoff'] for p in history): raise ValueError('Future labels')
        if self.month is not None and self.meta['model_fit_cutoff']>current['cutoff']:
            raise ValueError('Backward query')
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train)
            return y,w,p,{**m,'fallback':True}
        if self.month!=current['session'][:7]:
            if self.kind=='honest':
                fit=history[::2]; cal=history[1::2]
            else:
                n=max(60,int(np.ceil(len(history)/3))); fit=history[:-n]; cal=history[-n:]
            raw=matrix(fit,self.columns); self.median=median_values(raw)
            x=impute(raw,self.median); cx=impute(matrix(cal,self.columns),self.median)
            z=self.encode(fit); self.zcal=self.encode(cal)
            self.meta=dict(training_samples=len(fit),calibration_samples=len(cal),
                training_latest_end=max(p['end'] for p in history),
                model_fit_cutoff=current['cutoff'],fallback=False,
                honest_density_kind=self.kind,target_transform=self.scale)
            if self.kind=='honest':
                self.forest=ExtraTreesRegressor(n_estimators=128,max_depth=6,min_samples_leaf=20,
                    max_features=.8,n_jobs=1,random_state=271828).fit(x,z)
                self.leaves=self.forest.apply(cx)
            else:
                self.models=[]; predictions=[]
                for j in range(2):
                    model=LGBMRegressor(n_estimators=120,learning_rate=.04,num_leaves=7,
                        max_depth=3,min_child_samples=30,reg_lambda=10.,verbosity=-1,
                        n_jobs=1,random_state=271828,deterministic=True,force_col_wise=True)
                    model.fit(x,z[:,j]); self.models.append(model)
                    predictions.append(model.booster_.predict(cx))
                self.residual=self.zcal-np.column_stack(predictions)
            self.month=current['session'][:7]
        q=impute(matrix([current],self.columns),self.median)
        if self.kind=='honest':
            matches=self.leaves==self.forest.apply(q)[0]
            size=matches.sum(axis=0); usable=size>0
            w=(matches[:,usable]/size[usable]).mean(axis=1) if usable.any() else np.ones(len(self.zcal))
            w=w/w.sum(); z=self.zcal
        else:
            center=np.array([m.booster_.predict(q)[0] for m in self.models])
            z=self.residual+center; w=np.ones(len(z))/len(z)
        y=self.decode(z,current)
        return y,w,np.bincount(states(y),weights=w,minlength=4),self.meta
