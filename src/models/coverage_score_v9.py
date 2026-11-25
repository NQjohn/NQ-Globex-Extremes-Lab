"""Rank fixed-width joint rectangles with an explicitly joint binary objective.

Candidate locations for training are sampled independently of each row's target
from the pooled CLOSED training sample. No target-centered positive oversampling.
"""
import numpy as np
from lightgbm import LGBMClassifier
from src.models.indicator_research import matrix,median_values,impute
from src.models.extension_distributions import target_pairs,project_pairs
from src.prediction.weighted_rectangle import weighted_rectangle
from src.prediction.zones import width


class CoverageScoreDistribution:
    def __init__(self,columns):
        self.columns=columns;self.month=None

    def prepare(self,history,current,min_train=60):
        if current['mode']!='midnight':raise ValueError('Midnight research only')
        if any(p['end']>current['cutoff'] for p in history):raise ValueError('Future training row')
        month=current['session'][:7]
        if self.month==month:
            if self.meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query after future fit')
            return
        self.history=history[-504:]
        self.y=target_pairs(self.history)
        raw=matrix(self.history,self.columns);self.median=median_values(raw)
        x=impute(raw,self.median)
        self.meta=dict(training_samples=len(history),training_latest_end=max(p['end'] for p in history),
            model_fit_cutoff=current['cutoff'],calibration_samples=0,fallback=len(history)<180)
        self.classifier=None
        if len(history)>=180:
            rng=np.random.default_rng(271828)
            # 32 independent proposals per cap per row, including an exact
            # observed-prefix rectangle in every set. Width is an INPUT, not
            # a fitted parameter, so one model ranks both frozen caps.
            n=len(self.history);proposals=[];labels=[];expanded=[]
            for wm in ['W1','W2']:
                delta=np.asarray([np.floor(width(wm,p['anchor'])/.25)*.25/p['atr'] for p in self.history])
                ids_h=rng.integers(0,n-1,size=(n,32));ids_l=rng.integers(0,n-1,size=(n,32))
                own=np.arange(n)[:,None]
                ids_h+=ids_h>=own;ids_l+=ids_l>=own
                h=self.y[ids_h,0];l=self.y[ids_l,1]
                h=np.maximum(h-rng.random((n,32))*delta[:,None],0)
                l=np.maximum(l-rng.random((n,32))*delta[:,None],0)
                atr=np.asarray([p['atr'] for p in self.history])[:,None]
                known_h=np.asarray([p['observed'][0] for p in self.history])[:,None]
                known_l=np.asarray([p['observed'][1] for p in self.history])[:,None]
                h=np.maximum((np.round((known_h+h*atr)*4)/4-known_h)/atr,0)
                l=np.maximum((known_l-np.round((known_l-l*atr)*4)/4)/atr,0)
                h[:,0]=0;l[:,0]=0
                w=np.broadcast_to(delta[:,None],h.shape)
                proposals.append(np.stack([h,l,w],axis=2).reshape(-1,3))
                labels.append(((self.y[:,0,None]>=h)&(self.y[:,0,None]<=h+w)&
                    (self.y[:,1,None]>=l)&(self.y[:,1,None]<=l+w)).reshape(-1))
                expanded.append(np.repeat(x,32,axis=0))
            xx=np.column_stack([np.concatenate(expanded),np.concatenate(proposals)])
            yy=np.concatenate(labels).astype(int)
            if len(np.unique(yy))>1:
                self.classifier=LGBMClassifier(n_estimators=100,learning_rate=.05,num_leaves=15,
                    max_depth=5,min_child_samples=30,reg_lambda=10.,colsample_bytree=1.,
                    n_jobs=1,random_state=271828,deterministic=True,force_col_wise=True,verbosity=-1)
                self.classifier.fit(xx,yy)
            self.meta['coverage_training_examples']=len(yy)
            self.meta['coverage_training_positive_rate']=float(yy.mean())
        self.month=month

    def predict(self,current,width_model):
        if self.month is None:raise ValueError('prepare() required')
        if self.meta['training_latest_end']>current['cutoff'] or self.meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Future model')
        cap=width(width_model,current['anchor']);span=np.floor(cap/.25)*.25
        if self.classifier is None:
            points=project_pairs(self.y,current)
            (hz,lz),mass=weighted_rectangle(points,np.ones(len(points)),cap,current['observed'])
            return dict(hod_zone=hz,lod_zone=lz,width_cap=cap,metadata={**self.meta,
                'fallback':True,'coverage_rank_score':None,'predictive_rectangle_mass':mass})
        quantiles=[0,.02,.05,.1,.15,.2,.3,.4,.5,.6,.7,.8,.9,.95]
        delta=span/current['atr']
        hstart=np.unique(np.r_[0,np.maximum(np.quantile(self.y[:,0],quantiles)-.5*delta,0)])
        lstart=np.unique(np.r_[0,np.maximum(np.quantile(self.y[:,1],quantiles)-.5*delta,0)])
        a,b=np.meshgrid(hstart,lstart,indexing='ij');a=a.ravel();b=b.ravel()
        known_h,known_l=current['observed'];atr=current['atr']
        h0=np.maximum(np.round((known_h+a*atr)*4)/4,known_h)
        l1=np.minimum(np.round((known_l-b*atr)*4)/4,known_l)
        positions=np.column_stack([(h0-known_h)/atr,(known_l-l1)/atr,np.full(len(a),delta)])
        q=impute(matrix([current],self.columns),self.median)
        features=np.column_stack([np.repeat(q,len(a),axis=0),positions])
        # Predict on a matrix: no source feature names are meaningful for the
        # synthetic candidate-position columns.
        scores=self.classifier.booster_.predict(features)
        winner=int(np.argmax(scores))
        return dict(hod_zone=(float(h0[winner]),float(h0[winner]+span)),
            lod_zone=(float(l1[winner]-span),float(l1[winner])),width_cap=cap,
            metadata={**self.meta,'coverage_rank_score':float(scores[winner]),
                'coverage_score_is_calibrated':False,'predictive_rectangle_mass':None})

    def forecast(self,history,current,width_model):
        self.prepare(history,current)
        return self.predict(current,width_model)
