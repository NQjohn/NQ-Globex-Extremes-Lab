"""Matched random trees with squared-vector or direct joint decision gain."""
import hashlib,json
import numpy as np
from threadpoolctl import threadpool_limits
from src.models.distribution_forest_v15 import GRID,coverage_embedding
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.prediction.zones import width

SEED=271828;TREES=128;DEPTH=6;MIN_LEAF=20;MAX_FEATURES=.8
ACTIONS=np.array([(a,b) for a in GRID for b in GRID])


def split_gains(left_sums,left_counts,total,n,criterion):
    """Improvement in the unnormalized node objective, one per candidate."""
    left_sums=np.asarray(left_sums,dtype=float);counts=np.asarray(left_counts,dtype=float)
    right_sums=total-left_sums
    if criterion=='decision':
        return left_sums.max(axis=1)+right_sums.max(axis=1)-np.max(total)
    if criterion!='l2':raise ValueError('Unknown frozen policy criterion')
    return ((left_sums*left_sums).sum(axis=1)/counts
        +(right_sums*right_sums).sum(axis=1)/(n-counts)-(total*total).sum()/n)


def candidates(x,tree_index,path):
    """One uniform random threshold per chosen feature, seeded by tree/path."""
    seed=int.from_bytes(hashlib.sha256(f'{SEED}|{tree_index}|{path}'.encode()).digest()[:8],'little')
    rng=np.random.default_rng(seed)
    features=np.sort(rng.choice(x.shape[1],max(1,int(MAX_FEATURES*x.shape[1])),replace=False))
    uniform=rng.random(len(features))
    low=x[:,features].min(axis=0);high=x[:,features].max(axis=0)
    thresholds=low+(high-low)*uniform
    active=high>low
    return features[active],thresholds[active]


def fit_tree(x,rewards,criterion,tree_index,path='',depth=0):
    n=len(x);total=rewards.sum(axis=0)
    leaf=dict(scores=total/n,samples=n)
    if depth>=DEPTH or n<2*MIN_LEAF:return leaf
    features,thresholds=candidates(x,tree_index,path)
    if not len(features):return leaf
    left=x[:,features]<=thresholds
    counts=left.sum(axis=0);admissible=(counts>=MIN_LEAF)&(n-counts>=MIN_LEAF)
    if not admissible.any():return leaf
    features=features[admissible];thresholds=thresholds[admissible]
    left=left[:,admissible];counts=counts[admissible]
    sums=left.T.astype(float)@rewards
    gains=split_gains(sums,counts,total,n,criterion)
    # Features are ascending; exact gain ties select the smallest feature.
    winner=int(np.argmax(gains))
    if gains[winner]<=0:return leaf
    mask=left[:,winner]
    return dict(feature=int(features[winner]),threshold=float(thresholds[winner]),
        samples=n,gain=float(gains[winner]),
        left=fit_tree(x[mask],rewards[mask],criterion,tree_index,path+'L',depth+1),
        right=fit_tree(x[~mask],rewards[~mask],criterion,tree_index,path+'R',depth+1))


def tree_scores(tree,q):
    while 'feature' in tree:
        tree=tree['left'] if q[tree['feature']]<=tree['threshold'] else tree['right']
    return tree['scores']


def tree_counts(tree):
    if 'feature' not in tree:return 1,1
    a,b=tree_counts(tree['left']);c,d=tree_counts(tree['right'])
    return 1+a+c,b+d


def action_zones(current,width_model,action):
    cap=width(width_model,current['anchor']);span=np.floor(cap*4)/4
    h,l=current['observed'];a,b=ACTIONS[action];atr=current['atr']
    h0=max(float(np.round((h+a*atr)*4)/4),h)
    l1=min(float(np.round((l-b*atr)*4)/4),l)
    return (h0,h0+span),(l1-span,l1),cap


class CoveragePolicyRectangle(SmoothRectangle):
    def __init__(self,columns,criterion):
        if criterion not in ('baseline','l2','decision'):raise ValueError('Unknown frozen coverage policy')
        super().__init__(columns,'scott');self.columns=columns;self.criterion=criterion;self.models={}

    def prepare(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        for old in self.models.values():
            if old['meta']['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        old=self.models.get(width_model)
        if old is not None and old['month']==current['session'][:7]:return old
        if width_model not in ('W1','W2'):raise ValueError('Frozen caps only')
        raw=matrix(history,self.columns);median=median_values(raw);x=impute(raw,median)
        # This is the exact v15 menu and exact row-specific cap/tick reward.
        rewards=coverage_embedding(history)[:,0:64] if width_model=='W1' else coverage_embedding(history)[:,64:128]
        fallback=len(history)<180
        with threadpool_limits(limits=1):
            trees=[] if fallback else [fit_tree(x,rewards,self.criterion,i) for i in range(TREES)]
        counts=[tree_counts(t) for t in trees]
        meta=dict(training_samples=len(history),calibration_samples=0,
            training_latest_end=max(r['end'] for r in history),model_fit_cutoff=current['cutoff'],fallback=fallback,
            coverage_policy_criterion=self.criterion,coverage_policy_actions=64,
            coverage_policy_tree_count=len(trees),coverage_policy_total_nodes=sum(a for a,b in counts),
            coverage_policy_total_leaves=sum(b for a,b in counts),
            coverage_policy_training_sessions_sha256=hashlib.sha256(json.dumps([r['session'] for r in history],separators=(',',':')).encode()).hexdigest(),
            coverage_policy_score_is_calibrated=False,coverage_policy_is_density=False,
            mass_is_calibrated=False)
        fitted=dict(month=current['session'][:7],median=median,trees=trees,
            fallback_scores=rewards.mean(axis=0),meta=meta)
        self.models[width_model]=fitted
        return fitted

    def scores(self,history,current,width_model):
        fitted=self.prepare(history,current,width_model)
        q=impute(matrix([current],self.columns),fitted['median'])[0]
        trees=fitted['trees']
        scores=np.mean([tree_scores(t,q) for t in trees],axis=0) if trees else fitted['fallback_scores']
        return scores,fitted['meta']

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        if self.criterion=='baseline':
            result=super().forecast(history,current,width_model)
            return {**result,'metadata':{**result['metadata'],'coverage_policy_criterion':'baseline'}}
        scores,meta=self.scores(history,current,width_model)
        action=int(np.argmax(scores));hz,lz,cap=action_zones(current,width_model,action)
        return dict(hod_zone=hz,lod_zone=lz,width_cap=cap,state_probabilities=None,
            predictive_rectangle_mass=None,
            metadata={**meta,'coverage_policy_selected_action':action,
                'coverage_policy_selected_score':float(scores[action]),'coverage_policy_scores':scores.tolist()})
