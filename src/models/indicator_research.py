"""Past-only conditional samples for indicator ablations and a booster challenger."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits


def matrix(rows,columns):
    return np.asarray([[p['features'].get(k) for k in columns] for p in rows],dtype=float)


def median_values(x):
    return np.asarray([np.median(x[np.isfinite(x[:,j]),j]) if np.isfinite(x[:,j]).any() else 0. for j in range(x.shape[1])])


def impute(x,median):
    missing=~np.isfinite(x)
    return np.column_stack([np.where(missing,median,x),missing.astype(float)])


def labels(rows):
    return np.asarray([[(p['hod']-p['anchor'])/p['atr'],(p['lod']-p['anchor'])/p['atr']] for p in rows])


def neighbor_samples(history,current,columns,min_train=60):
    raw=matrix(history,columns);med=median_values(raw)
    x=impute(raw,med);q=impute(matrix([current],columns),med)[0]
    spread=np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0)
    spread=np.maximum(spread,1e-6)
    spread[len(columns):]=1. # binary missingness flags have unit distance
    distance=np.sum(((x-q)/spread)**2,axis=1)
    n=max(min_train,int(np.ceil(len(history)/4)))
    order=np.argsort(distance,kind='stable')[:n]
    selected=[history[i] for i in order]
    return labels(selected),dict(training_samples=len(selected),training_latest_end=max(p['end'] for p in selected),
        calibration_samples=0,model_fit_cutoff=None,fallback=False)


class MonthlyBooster:
    def __init__(self,columns):
        self.columns=columns;self.month=None;self.models=None

    def samples(self,history,current,min_train=60):
        if len(history)<180:
            points,meta=neighbor_samples(history,current,self.columns,min_train)
            meta['fallback']=True
            return points,meta
        month=current['session'][:7]
        if self.month!=month:
            count=max(30,int(np.ceil(len(history)/4)))
            fit=history[:-count];cal=history[-count:]
            raw=matrix(fit,self.columns);self.median=median_values(raw)
            x=impute(raw,self.median);y=labels(fit)
            cx=impute(matrix(cal,self.columns),self.median)
            self.models=[];cal_pred=[]
            with threadpool_limits(limits=1):
                for j in [0,1]:
                    model=HistGradientBoostingRegressor(loss='absolute_error',max_iter=100,
                        learning_rate=.05,max_leaf_nodes=7,min_samples_leaf=30,l2_regularization=10.,
                        early_stopping=False,random_state=271828)
                    model.fit(x,y[:,j]);cal_pred.append(model.predict(cx));self.models.append(model)
            self.residuals=labels(cal)-np.column_stack(cal_pred)
            self.metadata=dict(training_samples=len(fit),calibration_samples=len(cal),
                training_latest_end=max(p['end'] for p in history),model_fit_cutoff=current['cutoff'],fallback=False)
            self.month=month
        q=impute(matrix([current],self.columns),self.median)
        with threadpool_limits(limits=1):
            center=np.asarray([m.predict(q)[0] for m in self.models])
        assert self.metadata['training_latest_end']<=self.metadata['model_fit_cutoff']<=current['cutoff']
        return self.residuals+center,self.metadata
