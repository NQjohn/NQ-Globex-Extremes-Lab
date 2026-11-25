"""Closed-label hurdle states and conditional Gaussian-mixture scenarios."""
import numpy as np
from scipy.special import logsumexp
from scipy.stats import qmc,norm
from sklearn.mixture import GaussianMixture
from sklearn.linear_model import LogisticRegression
from src.models.extension_distributions import target_pairs,states,extension_neighbors,MonthlyDistribution
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

CONTEXT=('log_atr_price','observed_high','observed_low','path_rv','path_position','return_360')


def conditional_components(model,x,dimensions):
    means=[];covariances=[];logs=[]
    for weight,mean,cov in zip(model.weights_,model.means_,model.covariances_):
        xx=cov[:dimensions,:dimensions];yx=cov[dimensions:,:dimensions]
        delta=x-mean[:dimensions];sol=np.linalg.solve(xx,delta)
        sign,det=np.linalg.slogdet(xx)
        if sign<=0:raise ValueError('Nonpositive conditioning covariance')
        logs.append(np.log(weight)-.5*(dimensions*np.log(2*np.pi)+det+delta@sol))
        means.append(mean[dimensions:]+yx@sol)
        c=cov[dimensions:,dimensions:]-yx@np.linalg.solve(xx,cov[:dimensions,dimensions:])
        covariances.append((c+c.T)/2)
    logs=np.asarray(logs)
    if not np.isfinite(logs).all():raise ValueError('Nonfinite conditional likelihood')
    return np.exp(logs-logsumexp(logs)),means,covariances


class ConditionalHurdleMixture:
    def __init__(self):
        self.columns=CONTEXT;self.month=None
        self.normal=norm.ppf(qmc.Sobol(2,scramble=True,seed=271828).random_base2(6))

    def design(self,rows):
        x=impute(matrix(rows,self.columns),self.median)
        return np.clip((x-self.center)/self.scale,-10,10)

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.month is not None and self.meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train)
            return y,w,p,{**m,'fallback':True,'conditional_density_kind':'mixture','predictive_scenarios':False}
        if self.month!=current['session'][:7]:
            raw=matrix(history,self.columns);self.median=median_values(raw)
            x=impute(raw,self.median);self.center=np.median(x,axis=0)
            spread=np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0)
            self.scale=np.where(spread>1e-6,spread,1.);self.scale[len(self.columns):]=1.
            x=self.design(history);self.y=target_pairs(history);state=states(self.y)
            self.prior=np.bincount(state,minlength=4)/len(state);self.classifier=None
            if len(np.unique(state))>1:
                self.classifier=LogisticRegression(C=.1,max_iter=500,solver='lbfgs',random_state=271828).fit(x,state)
            self.models={};self.severity={};self.rare=[];self.unconverged=[]
            for s in [1,2,3]:
                mask=state==s;self.severity[s]=self.y[mask]
                active=[j for j in range(2) if s&(1<<j)]
                n=int(mask.sum())
                if n<30:self.rare.append(s);continue
                z=np.log(self.y[mask][:,active]);med=np.median(z,axis=0)
                spread=np.quantile(z,.75,axis=0)-np.quantile(z,.25,axis=0)
                scale=np.where(spread>1e-6,spread,1.)
                joint=np.column_stack([x[mask],(z-med)/scale])
                model=GaussianMixture(n_components=2 if n>=60 else 1,covariance_type='full',
                    reg_covar=.05,max_iter=100,n_init=1,random_state=271828).fit(joint)
                if not model.converged_:self.unconverged.append(s);continue
                self.models[s]=(model,med,scale,active)
            self.meta=dict(training_samples=len(history),training_latest_end=max(r['end'] for r in history),
                model_fit_cutoff=current['cutoff'],calibration_samples=0,fallback=False,
                conditional_density_kind='mixture',predictive_scenarios=True,
                mixture_fitted_states=list(self.models),mixture_rare_states=self.rare,
                mixture_unconverged_states=self.unconverged)
            self.month=current['session'][:7]
        q=self.design([current])[0];p=self.prior.copy()
        if self.classifier is not None:
            p=np.zeros(4);p[self.classifier.classes_.astype(int)]=self.classifier.predict_proba(q[None,:])[0]
        points=[];weights=[];clipped=0;empirical=[]
        if p[0]>0:points.append(np.zeros((1,2)));weights.append(np.array([p[0]]))
        for s in [1,2,3]:
            if p[s]<=0:continue
            if s not in self.models:
                y=self.severity[s]
                if not len(y):raise ValueError('Unsupported positive state mass')
                points.append(y);weights.append(np.full(len(y),p[s]/len(y)));empirical.append(s);continue
            model,med,scale,active=self.models[s]
            mix,means,covs=conditional_components(model,q,len(q))
            for mass,mean,cov in zip(mix,means,covs):
                eig,vec=np.linalg.eigh(cov);root=vec@np.diag(np.sqrt(np.maximum(eig,1e-10)))
                logy=(self.normal[:,:len(active)]@root.T+mean)*scale+med
                clipped+=int(((logy< -20)|(logy>20)).sum())
                y=np.zeros((64,2));y[:,active]=np.exp(np.clip(logy,-20,20))
                points.append(y);weights.append(np.full(64,p[s]*mass/64))
        y=np.vstack(points);w=np.concatenate(weights);w/=w.sum()
        return y,w,np.bincount(states(y),weights=w,minlength=4),{**self.meta,
            'mixture_scenario_nodes':len(y),'mixture_empirical_states':empirical,
            'mixture_log_clip_count':clipped,'mixture_predicted_state_mass':p.tolist()}


class ConditionalMixtureRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','compact','mixture'):raise ValueError('Unknown frozen density')
        super().__init__(columns,'scott');self.kind=kind
        if kind=='compact':self.model=MonthlyDistribution(CONTEXT,'leaf_forest',manage_threads=False)
        if kind=='mixture':self.model=ConditionalHurdleMixture()

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        result=super().forecast(history,current,width_model)
        return {**result,'metadata':{**result['metadata'],'conditional_density_kind':self.kind}}
