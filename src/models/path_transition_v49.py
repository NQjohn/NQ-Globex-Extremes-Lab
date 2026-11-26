"""Closed-session empirical Markov scenarios with an independent matched control."""
import hashlib,json
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.models.extension_distributions import states

ROOT=Path(__file__).resolve().parents[2]
UNIFORMS=np.random.RandomState(271828).random_sample((512,18))
UNIFORMS.setflags(write=False)


def digest(value):
    if isinstance(value,np.ndarray):return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def closed_payload(row,cutoff):
    # The temporal guard must precede ANY private-future payload inspection.
    if pd.Timestamp(row['header']['end'])>pd.Timestamp(cutoff):raise ValueError('Unclosed path payload')
    payload=row['private_future']
    if pd.Timestamp(payload['available_at'])!=pd.Timestamp(row['header']['end']):raise ValueError('Path payload availability mismatch')
    return payload


def initial_valid(row):
    h=row['header'];p=row['known_initial'];cut=pd.Timestamp(h['cutoff'])
    if p.get('source_latest') is not None and pd.Timestamp(p['source_latest'])>cut:raise ValueError('Future initial source')
    if not p.get('available'):return False
    atr=h.get('atr')
    if atr is None or not np.isfinite(atr) or atr<=0:return False
    values=[p.get(k) for k in ['C','U','D','close','high','low']]
    if any(v is None for v in values) or not np.isfinite(values).all():return False
    C,U,D=values[:3]
    with np.errstate(over='ignore',invalid='ignore'):finite_range=np.isfinite(U+D)
    return bool(finite_range and U>=0 and D>=0 and -D<=C<=U and p['close']==h['anchor'] and p['low']>0
        and p['high']<=h['observed'][0] and p['low']>=h['observed'][1] and p['high']>=p['close']>=p['low'])


def pair_keys(row):
    previous=row['known_initial']['signature'];result=[]
    for block in row['calendar']['future_blocks']:
        result.append(previous+' -> '+block['signature']);previous=block['signature']
    return result


def fit_transition_library(rows,cutoff):
    closed=sorted([r for r in rows if pd.Timestamp(r['header']['end'])<=pd.Timestamp(cutoff)],
        key=lambda r:r['header']['session'])[-504:]
    transitions={};donors=[];rejected=Counter()
    for row in closed:
        payload=closed_payload(row,cutoff)
        if not payload.get('training_valid') or not payload.get('complete') or not initial_valid(row):
            rejected[payload.get('reason') or 'invalid_closed_source']+=1;continue
        if not valid_template(row):rejected['invalid_closed_template']+=1;continue
        blocks=payload['blocks'];template=row['calendar']['future_blocks']
        if len(blocks)!=len(template) or any(b['signature']!=t['signature'] for b,t in zip(blocks,template)):
            raise ValueError('Closed path calendar mismatch')
        quads=np.asarray([[b[k] for k in ['G','C','U','D']] for b in blocks],dtype=float)
        if quads.shape!=(len(blocks),4) or not np.isfinite(quads).all() or (quads[:,2:]<0).any() or (quads[:,1]<-quads[:,3]).any() or (quads[:,1]>quads[:,2]).any():
            rejected['invalid_closed_quadruples']+=1;continue
        for block,expected in zip(blocks,template):
            if pd.Timestamp(block['source_latest'])>pd.Timestamp(expected['end']):raise ValueError('Future closed source')
        with np.errstate(over='ignore',invalid='ignore'):ranges=quads[:,2]+quads[:,3]
        if not np.isfinite(ranges).all():rejected['nonfinite_closed_state']+=1;continue
        donors.append(row['header']['session']);previous=np.array([row['known_initial']['C'],row['known_initial']['U']+row['known_initial']['D']])
        for key,quad in zip(pair_keys(row),quads):
            entry=transitions.setdefault(key,dict(ids=[],x=[],quadruples=[]))
            entry['ids'].append(row['header']['session']);entry['x'].append(previous);entry['quadruples'].append(quad)
            previous=np.array([quad[1],quad[2]+quad[3]])
    numerical_error=None
    for entry in transitions.values():
        entry['x']=np.asarray(entry['x']);entry['quadruples']=np.asarray(entry['quadruples'])
        with np.errstate(over='ignore',invalid='ignore'):
            spread=np.quantile(entry['x'],.75,axis=0)-np.quantile(entry['x'],.25,axis=0)
        if not np.isfinite(spread).all():numerical_error='nonfinite_transition_scaler'
        entry['scale']=np.where(spread>1e-6,spread,1.)
        entry['K_nominal']=max(60,int(np.ceil(len(entry['ids'])/4)))
    return dict(fit_cutoff=pd.Timestamp(cutoff),latest_end=max((pd.Timestamp(r['header']['end']) for r in closed),default=None),
        source_window_ids=[r['header']['session'] for r in closed],donor_ids=donors,rejected=dict(rejected),transitions=transitions,numerical_error=numerical_error)


def valid_template(row):
    template=row['calendar']['future_blocks'];cut=pd.Timestamp(row['header']['cutoff']);end=pd.Timestamp(row['header']['end'])
    if not template or len(template)>18 or row['known_initial']['signature']!='initial_23:00_60m_gap0m':return False
    previous=cut
    for index,block in enumerate(template):
        start=pd.Timestamp(block['start']);stop=pd.Timestamp(block['end'])
        if start.tzinfo is None or stop.tzinfo is None or start<previous or stop<=start or stop>end:return False
        if start.value%pd.Timedelta(minutes=5).value or stop.value%pd.Timedelta(minutes=5).value:return False
        if index==0 and start!=cut:return False
        duration=(stop-start).total_seconds()/60;gap=(start-previous).total_seconds()/60
        if duration%5 or gap%5 or duration>60 or stop>start.tz_convert('UTC').floor('h')+pd.Timedelta(hours=1):return False
        expected=f'{start.tz_convert("America/New_York").strftime("%H:%M")}_{int(duration)}m_gap{int(gap)}m'
        if block['signature']!=expected:return False
        previous=stop
    return previous==end


def choose_donors(entry,query_states,uniforms,kind):
    """Vectorized distances and canonical rank-to-ID inverseCDF sampling."""
    n=len(entry['ids']);count=len(query_states)
    if n<60:raise ValueError('Insufficient transition donors')
    if not np.isfinite(entry['scale']).all() or (np.asarray(entry['scale'])<=0).any():raise FloatingPointError('Invalid transition scaler')
    if kind=='independent':mask=np.ones((count,n),dtype=bool)
    else:
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            delta=(np.asarray(query_states)[:,None,:]-entry['x'][None,:,:])/entry['scale']
            d2=delta[:,:,0]**2+delta[:,:,1]**2
        if not np.isfinite(d2).all():raise FloatingPointError('Nonfinite squared transition distances')
        threshold=np.partition(d2,entry['K_nominal']-1,axis=1)[:,entry['K_nominal']-1]
        mask=d2<=threshold[:,None]
    actual=mask.sum(axis=1);rank=np.floor(uniforms*actual).astype(int)
    # x/quadruples/ids already chronological; all exact threshold ties included.
    positions=np.argmax(np.cumsum(mask,axis=1)>rank[:,None],axis=1)
    return positions,actual


def simulate_paths(current,archive_row,library,kind,uniforms=UNIFORMS):
    template=archive_row['calendar']['future_blocks'];keys=pair_keys(archive_row)
    if not valid_template(archive_row):raise ValueError('unsupported_calendar')
    if library.get('numerical_error'):raise FloatingPointError(library['numerical_error'])
    for key in keys:
        if key not in library['transitions'] or len(library['transitions'][key]['ids'])<60:raise ValueError('insufficient_transition_support')
    initial=archive_row['known_initial'];n=512;a=float(current['atr'])
    close=np.full(n,float(current['anchor']));high=np.full(n,float(current['observed'][0]));low=np.full(n,float(current['observed'][1]))
    state=np.tile([initial['C'],initial['U']+initial['D']],(n,1));diagnostics={};choices=[]
    with np.errstate(over='raise',invalid='raise',divide='raise'):
        for slot,key in enumerate(keys):
            entry=library['transitions'][key];ids,actual=choose_donors(entry,state,uniforms[:,slot],kind)
            quad=entry['quadruples'][ids];G,C,U,D=quad.T
            opening=close+a*G;bh=opening+a*U;bl=opening-a*D;close=opening+a*C
            if not np.isfinite(np.column_stack([opening,bh,bl,close])).all() or (np.column_stack([opening,bh,bl,close])<=0).any() or (bh<np.maximum(opening,close)).any() or (bl>np.minimum(opening,close)).any():
                raise FloatingPointError('Incoherent simulated price path')
            high=np.maximum(high,bh);low=np.minimum(low,bl);state=np.column_stack([C,U+D]);choices.append(ids.astype('<i8'))
            nominal=entry['K_nominal'];hist=dict(sorted(Counter(int(v) for v in actual).items()))
            diagnostics[key]=dict(N=len(entry['ids']),K_nominal=nominal,K_actual_min=int(actual.min()),
                K_actual_max=int(actual.max()),K_actual_mean=float(actual.mean()),K_actual_histogram=hist,
                boundary_tie_expansion_paths=int((actual>nominal).sum()) if kind=='markov' else 0,
                scaler=entry['scale'].tolist(),donor_sessions_sha256=digest(entry['ids']))
        scenarios=np.column_stack([(high-current['observed'][0])/a,(current['observed'][1]-low)/a])
        if not np.isfinite(scenarios).all() or (scenarios<0).any():raise FloatingPointError('Invalid scenario extensions')
        # Guard second moments AND tick/projection arithmetic before Scott rendering.
        np.square(scenarios);np.square(scenarios*a);np.multiply(np.column_stack([high,low]),4.)
    return scenarios,dict(path_transition_diagnostics=diagnostics,path_choices_sha256=digest(np.column_stack(choices)),
        path_scenarios_sha256=digest(scenarios),path_uniforms_sha256=digest(uniforms))


class FixedPayload:
    def samples(self,*args):return self.payload


class PathTransitionRectangle:
    def __init__(self,columns,kind,archive_rows=None,root=None):
        if kind not in ('baseline','independent','markov'):raise ValueError('Unknown frozen path method')
        self.kind=kind;self.baseline=SmoothRectangle(columns,'scott');self.renderer=SmoothRectangle([],'scott')
        self.renderer.model=FixedPayload();self.library=None;self.month=None;self.rows=[];self.by_session={};self.last_cut=None
        self.path_archive_sha256=None;self.path_archive_manifest_sha256=None;self.path_source_manifest=[]
        if kind=='baseline':return
        if archive_rows is None:
            root=Path(root or ROOT);name='data/processed/path_transition_archive_v49.json';origin='data/manifests/path_transition_archive_v49.json'
            raw=(root/name).read_bytes();manifest_raw=(root/origin).read_bytes();manifest=json.loads(manifest_raw)
            self.path_archive_sha256=hashlib.sha256(raw).hexdigest();self.path_archive_manifest_sha256=hashlib.sha256(manifest_raw).hexdigest()
            if self.path_archive_sha256!=manifest['output_sha256']:raise ValueError('Immutable path archive changed')
            archive_rows=json.loads(raw)['rows'];self.path_source_manifest=[dict(file=name,sha256=self.path_archive_sha256,
                origin_manifest=origin,origin_manifest_sha256=self.path_archive_manifest_sha256)]
        for row in archive_rows:
            header=row['header'];sid=header['session'];cut=pd.Timestamp(header['cutoff']);end=pd.Timestamp(header['end'])
            if header['mode']!='midnight' or sid>='2025-01-01' or cut.tzinfo is None or end.tzinfo is None or end<=cut or cut>=pd.Timestamp('2025-01-01T00:00Z') or end>=pd.Timestamp('2025-01-01T00:00Z'):raise ValueError('Invalid archive header or final reserve')
            if sid in self.by_session:raise ValueError('Duplicate path archive session')
            self.by_session[sid]=row
        self.rows=sorted(self.by_session.values(),key=lambda r:r['header']['session'])

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        cut=pd.Timestamp(current['cutoff'])
        if self.last_cut is not None and cut<self.last_cut:raise ValueError('Backward path query')
        self.last_cut=cut
        reference=self.baseline.forecast(history,current,width_model)
        meta=dict(path_mode=self.kind,path_fit_cutoff=None,path_training_latest_end=None,path_initial_source_latest=None,
            path_archive_sha256=self.path_archive_sha256,path_archive_manifest_sha256=self.path_archive_manifest_sha256,
            path_fallback_reason=None,path_simulated_paths=0)
        if self.kind=='baseline':return {**reference,'metadata':{**reference['metadata'],**meta}}
        row=self.by_session.get(current['session'])
        if row is None:raise ValueError('Missing current path archive row')
        header=row['header']
        for key in ['session','mode','contract','anchor','atr','observed']:
            if header[key]!=current.get(key):raise ValueError('Current path snapshot mismatch: '+key)
        for key in ['cutoff','end']:
            if pd.Timestamp(header[key])!=pd.Timestamp(current[key]):raise ValueError('Current path snapshot mismatch: '+key)
        meta['path_initial_source_latest']=row['known_initial'].get('source_latest')
        if self.month!=current['session'][:7]:
            self.library=fit_transition_library(self.rows,current['cutoff']);self.month=current['session'][:7]
        library=self.library
        if library['fit_cutoff']>pd.Timestamp(current['cutoff']):raise ValueError('Future path fit')
        meta.update(path_fit_cutoff=library['fit_cutoff'],path_training_latest_end=library['latest_end'],
            path_source_window_count=len(library['source_window_ids']),path_source_window_sha256=digest(library['source_window_ids']),
            path_complete_donor_count=len(library['donor_ids']),path_donor_sessions_sha256=digest(library['donor_ids']),
            path_quality_rejections=library['rejected'])
        reason=None;diagnostics={}
        if not initial_valid(row):reason='initial_invalid'
        else:
            try:scenarios,diagnostics=simulate_paths(current,row,library,self.kind)
            except ValueError as error:
                if str(error) not in ('unsupported_calendar','insufficient_transition_support'):
                    raise
                reason=str(error)
            except (FloatingPointError,OverflowError):reason='numerical_simulation'
        if reason is not None:
            return {**reference,'metadata':{**reference['metadata'],**meta,'path_fallback_reason':reason,'path_fallback':True}}
        weights=np.ones(512)/512;prob=np.bincount(states(scenarios),weights=weights,minlength=4)
        payload_meta={**meta,**diagnostics,'path_simulated_paths':512,'path_fallback':False,
            'path_is_observed_market_data':False,'path_mass_is_calibrated':False,
            'training_samples':len(library['donor_ids']),'calibration_samples':0,'fallback':False,
            'training_latest_end':library['latest_end'],'model_fit_cutoff':library['fit_cutoff'],
            'baseline_training_samples':reference['metadata'].get('training_samples'),
            'baseline_model_fit_cutoff':reference['metadata'].get('model_fit_cutoff')}
        self.renderer.model.payload=(scenarios,weights,prob,payload_meta);self.renderer.key=None
        try:
            with np.errstate(over='raise',invalid='raise',divide='raise'):
                return self.renderer.forecast(history,current,width_model)
        except (FloatingPointError,OverflowError):
            return {**reference,'metadata':{**reference['metadata'],**meta,'path_fallback_reason':'numerical_renderer','path_fallback':True}}
