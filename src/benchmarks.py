"""E02.4: fixed benchmarks, fractional top-fifth scoring and lag sensitivity.
Run: python src/benchmarks.py --self-test
     python src/benchmarks.py --panel-run <private E02.1 run directory>
No fitted model. Outputs are private; only share aggregate terminal output.
"""
import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from panel import FEATURES_A, KEYS, build_panel, geography, require

RANK_RULES = ('momentum_1y', 'momentum_5y', 'reversal_1y', 'reversal_5y',
              'historical_excess_shrunk', 'zero_excess')
ABS_RULES = ('zero_growth', 'historical_mean', 'historical_median', 'trailing_5y')
TOL = 1e-10


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify_stage(run, hashes):
    require(len(hashes) == 35, 'Expected 35 input fingerprints')
    files = [p for p in (run/'frozen').rglob('*') if p.is_file()]
    for name, expected in hashes.items():
        matches = [p for p in files if p.name == name]
        require(len(matches) == 1, 'Missing or ambiguous staged input: '+name)
        require(digest(matches[0]) == expected, 'Staged input mismatch: '+name)


def weighted_median(values, weights):
    x = np.asarray(values, float)
    w = np.asarray(weights, float)
    require(len(x) > 0 and np.isfinite(x).all() and np.isfinite(w).all()
            and (w > 0).all(), 'Invalid weighted median inputs')
    order = np.argsort(x, kind='stable')
    x, w = x[order], w[order]
    cum = np.cumsum(w)/w.sum()
    i = min(int(np.searchsorted(cum, .5)), len(x)-1)
    if i+1 < len(x) and np.isclose(cum[i], .5, atol=1e-12, rtol=0):
        return float((x[i]+x[i+1])/2)
    return float(x[i])


def freeze_roster(panel, lag):
    """No origin or endpoint HPI requirement beyond the feature reference date."""
    require(lag in (0,1), 'Unexpected reference lag')
    r = panel.loc[panel.roster_A, KEYS+FEATURES_A].copy()
    r['feature_year'] = r.year
    r['year'] += lag
    r = r.loc[r.year.le(2020)].sort_values(KEYS).reset_index(drop=True)
    require(not r.duplicated(KEYS).any(), 'Duplicate frozen roster keys')
    require(r.feature_year.eq(r.year-lag).all(), 'Reference year mismatch')
    require(np.isfinite(r[FEATURES_A]).all().all(), 'Incomplete predictors')
    return r


def target_table(panel, roster):
    """Attach exact start/end values after eligibility is fixed."""
    v = panel[KEYS+['hpi']]
    y = roster[KEYS].merge(v, on=KEYS, how='left', validate='one_to_one')
    y['endpoint_year'] = y.year+5
    end = v.rename(columns={'year':'endpoint_year','hpi':'endpoint_value'})
    y = y.merge(end, on=['source','market','zip_code','endpoint_year'],
                how='left', validate='one_to_one')
    y['label_available'] = np.isfinite(y.hpi)&y.hpi.gt(0)&np.isfinite(y.endpoint_value)&y.endpoint_value.gt(0)
    y['g'] = (100*(y.endpoint_value/y.hpi-1)).where(y.label_available)
    y['M'] = y.groupby(['source','market','year']).g.transform('mean')
    y['e'] = y.g-y.M
    require(y.label_available.eq(np.isfinite(y.g)).all(), 'Invalid labels')
    require(np.allclose(y.groupby(['source','market','year']).e.mean().dropna(),
                        0, atol=1e-10), 'Excess mean mismatch')
    return y


def mature_labels(labels, t):
    return labels.loc[labels.label_available & labels.endpoint_year.lt(t)].copy()


def constant(x):
    x = np.asarray(x, float)
    return len(x) < 2 or np.allclose(x, x[0], atol=TOL, rtol=0)


def select_weights(scores):
    """Fractional exact boundary ties, no arbitrary ZIP tie breaker."""
    x = np.asarray(scores, float)
    require(len(x)>0 and np.isfinite(x).all(), 'Nonfinite scores')
    k = math.ceil(.2*len(x))
    if constant(x):
        return np.full(len(x), k/len(x)), k, len(x)
    cutoff = np.sort(x)[-k]
    above, ties = x>cutoff, x==cutoff
    w = above.astype(float)
    w[ties] = (k-above.sum())/ties.sum()
    require(np.isclose(w.sum(), k) and ((w>=0)&(w<=1)).all(), 'Selection mass')
    return w, k, int(ties.sum())


def make_scores(test, train, t):
    """Only origin features and strictly mature training labels are consumed."""
    require(len(test)>0 and test.year.eq(t).all(), 'Wrong test origin')
    require(len(train)>0 and train.endpoint_year.lt(t).all(), 'Maturity violation')
    require(train.label_available.all() and np.isfinite(train.g).all(), 'Invalid train labels')
    w = 1/train.groupby('year').year.transform('size')
    hmean = float(np.average(train.g, weights=w))
    hmedian = weighted_median(train.g, w)
    past = train.groupby('zip_code').e.agg(['sum','count'])
    history = (past['sum']/(past['count']+5)).reindex(test.zip_code).fillna(0).to_numpy()
    p1, p5 = test.past_growth_1y.to_numpy(), test.past_growth_5y.to_numpy()
    m1, m5 = p1-p1.mean(), p5-p5.mean()
    score_map = {
        'momentum_1y':m1,'momentum_5y':m5,'reversal_1y':-m1,
        'reversal_5y':-m5,'historical_excess_shrunk':history,
        'zero_excess':np.zeros(len(test)),
        'zero_growth':np.zeros(len(test)),
        'historical_mean':np.full(len(test),hmean),
        'historical_median':np.full(len(test),hmedian),
        'trailing_5y':p5,
    }
    q10,q90 = np.quantile(train.g,[.1,.9])
    result=[]
    for name, values in score_map.items():
        wsel,k,ties=select_weights(values)
        f=test[KEYS+['feature_year']].copy()
        f['method']=name
        f['kind']='ranking' if name in RANK_RULES else 'absolute'
        f['score']=values; f['selection_weight']=wsel
        f['k']=k; f['boundary_tie_count']=ties
        f['constant_scores']=constant(values)
        f['training_rows']=len(train); f['training_years']=train.year.nunique()
        f['latest_training_endpoint']=int(train.endpoint_year.max())
        f['training_q10']=q10; f['training_q90']=q90
        result.append(f)
    return pd.concat(result,ignore_index=True)


def evaluate_group(scores, labels):
    """Selection is already frozen. Never replace missing selected outcomes."""
    z = scores.merge(labels[KEYS+['g','label_available']], on=KEYS,
                     how='left', validate='one_to_one', indicator=True)
    require(z._merge.eq('both').all(),'Score/label key mismatch')
    require(z.latest_training_endpoint.lt(z.year).all(),'Maturity violation')
    y=z.g.to_numpy(float); x=z.score.to_numpy(float); w=z.selection_weight.to_numpy(float)
    obs=np.isfinite(y)
    require(np.array_equal(obs,z.label_available.to_numpy(bool)), 'Label flag mismatch')
    n=len(z); k=int(z.k.iloc[0]); selected=w>0
    require(np.isclose(w.sum(),k),'Selection mass mismatch')
    wm=float(w[obs].sum())
    rank=np.nan
    if obs.sum()>=2 and not constant(x) and not constant(x[obs]) and not constant(y[obs]):
        rank=float(pd.Series(x[obs]).rank(method='average').corr(pd.Series(y[obs]).rank(method='average')))
    market=float(y[obs].mean()) if obs.any() else np.nan
    top=float(np.average(y[obs],weights=w[obs])) if wm>0 else np.nan
    lift=top-market
    # Explicit stress scenario, not an imputed evaluation metric.
    stressed=np.where(obs,y,np.where(selected,z.training_q10.iloc[0],z.training_q90.iloc[0]))
    stress_lift=float(np.average(stressed,weights=w)-stressed.mean())
    out={'origin':int(z.year.iloc[0]),'method':z.method.iloc[0],'kind':z.kind.iloc[0],
         'roster':n,'observed':int(obs.sum()),'missing':int((~obs).sum()),'k':k,
         'selected_distinct':int(selected.sum()),'selected_observed_distinct':int((selected&obs).sum()),
         'label_coverage_pct':100*obs.mean(),'selected_coverage_pct':100*wm/k,
         'selected_distinct_coverage_pct':100*(selected&obs).sum()/selected.sum(),
         'boundary_tie_count':int(z.boundary_tie_count.iloc[0]),'constant_scores':bool(z.constant_scores.iloc[0]),
         'market_growth':market,'selected_growth':top,'lift':lift,'spearman':rank,
         'stress_lift':stress_lift,'stress_direction_retained':bool(lift>0 and stress_lift>0),
         'training_years':int(z.training_years.iloc[0]),'training_rows':int(z.training_rows.iloc[0]),
         'latest_training_endpoint':int(z.latest_training_endpoint.iloc[0]),
         'MAE':np.nan,'RMSE':np.nan,'bias':np.nan,'R2':np.nan}
    if z.kind.iloc[0]=='absolute' and obs.any():
        d=x[obs]-y[obs]; mse=np.mean(d*d)
        out.update(MAE=float(np.mean(np.abs(d))),RMSE=float(np.sqrt(mse)),bias=float(d.mean()))
        if not constant(y[obs]):
            out['R2']=float(1-mse/np.mean((y[obs]-market)**2))
    return out


def aggregate(metrics):
    rows=[]
    for (mode,sample,method,kind),f in metrics.groupby(['mode','sample','method','kind'],sort=False):
        schedules={'all':f,**{f'offset_{i}':f.loc[(f.origin-1995)%5==i] for i in range(5)}}
        for schedule,g in schedules.items():
            if g.empty: continue
            n=len(g)
            rows.append({'mode':mode,'sample':sample,'schedule':schedule,'method':method,'kind':kind,
                         'origins':n,'mean_spearman':g.spearman.mean(),'mean_lift':g.lift.mean(),
                         'positive_lift_pct':100*g.lift.gt(TOL).sum()/n,
                         'defined_rank_pct':100*g.spearman.notna().sum()/n,
                         'mean_stress_lift':g.stress_lift.mean(),
                         'min_label_coverage_pct':g.label_coverage_pct.min(),
                         'min_selected_coverage_pct':g.selected_coverage_pct.min(),
                         'min_distinct_selected_coverage_pct':g.selected_distinct_coverage_pct.min(),
                         'origins_roster_ge132':int(g.roster.ge(132).sum()),
                         'origins_observed_ge50':int(g.observed.ge(50).sum()),
                         'mean_MAE':g.MAE.mean(),'mean_RMSE':g.RMSE.mean(),'mean_bias':g.bias.mean(),
                         'mean_R2':g.R2.mean()})
    return pd.DataFrame(rows)


def self_test():
    w,k,t=select_weights([9,8,8,1,0,0])
    require(k==2 and t==2 and np.allclose(w,[1,.5,.5,0,0,0]),'Fractional ties test')
    w,k,t=select_weights(np.zeros(6))
    require(k==2 and t==6 and np.allclose(w,1/3),'Constant selection test')
    require(weighted_median([1,2,9],[1,1,2])==5.5,'Median midpoint test')
    test=pd.DataFrame({'source':'FHFA','market':'test','zip_code':[f'{55001+i}' for i in range(6)],
                       'year':2020,'feature_year':2019,'past_growth_1y':[9,8,8,1,0,0],
                       'past_growth_5y':[5,4,4,1,0,0]})
    train=pd.DataFrame({'year':[2013,2014,2014],'endpoint_year':[2018,2019,2019],
                        'zip_code':['55001','55001','55002'],'label_available':True,
                        'g':[10.,20.,0.],'e':[0.,10.,-10.]})
    all_labels=pd.concat([train,pd.DataFrame({'year':[2015,2020],'endpoint_year':[2020,2025],
                       'zip_code':['55001','55002'],'label_available':True,'g':[100.,1000.],'e':[100.,1000.]})],ignore_index=True)
    frozen=make_scores(test,mature_labels(all_labels,2020),2020)
    pd.testing.assert_frame_equal(frozen,make_scores(test,train,2020))
    f=frozen.loc[frozen.method.eq('momentum_1y')]
    actual=test[KEYS].copy(); actual['g']=[np.nan,20.,10.,0.,0.,0.]
    actual['label_available']=actual.g.notna()
    m=evaluate_group(f,actual)
    require(np.isclose(m['selected_coverage_pct'],50) and np.isclose(m['lift'],9),'Missing selection test')
    require(m['stress_lift']<m['lift'],'Missing stress test')
    zero=evaluate_group(frozen.loc[frozen.method.eq('zero_excess')],actual)
    require(np.isnan(zero['spearman']) and np.isclose(zero['lift'],0),'Zero rank test')
    shifted=f.copy(); shifted['score']+=123
    require(np.isclose(evaluate_group(shifted,actual)['spearman'],m['spearman']),'Shift rank test')
    h=test[KEYS+['feature_year']].copy()
    for col in FEATURES_A: h[col]=1.
    h['roster_A']=True; h['year']=2019
    lag=freeze_roster(h,1)
    require(lag.year.eq(2020).all() and lag.feature_year.eq(2019).all(),'Lag roster test')
    print('Synthetic tests: ties, constants, median, maturity, future-label isolation, missing selection, stress, shift, lag PASS')


def main(previous):
    meta=json.loads((previous/'run_metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require(meta['experiment']=='E02.1','Wrong prior run')
    hashes=meta['input_hashes']
    verify_stage(previous,hashes)
    old_roster=previous/'FHFA_A_roster_PRIVATE.csv'
    require(digest(old_roster)==meta['roster_sha256'],'Prior roster changed')
    out=Path(tempfile.mkdtemp(prefix='E02_benchmarks_')).resolve()
    print('Private run directory:',out,flush=True)
    geo=geography(pd.read_csv(previous/'frozen'/'2025_Gaz_zcta_national.zip',sep='|',compression='zip',dtype={'GEOID':str}))
    hpi=pd.read_csv(previous/'frozen'/'hpi_at_zip5.csv',dtype={'zip_code':str})
    p=build_panel(hpi,geo)
    require(len(geo)==155 and len(p)==6340 and p.roster_A.sum()==5556,'Panel counts mismatch')
    check=out/'E02_1_roster_rebuilt_PRIVATE.csv'
    p[KEYS+['roster_A','exclusion_reason','reporting_cutoff','known_at','availability_status']].to_csv(check,index=False)
    require(digest(check)==meta['roster_sha256'],'Reconstructed roster differs')
    rosters={name:freeze_roster(p,lag) for name,lag in [('main',0),('lag1',1)]}
    common=rosters['main'][KEYS].merge(rosters['lag1'][KEYS],on=KEYS,validate='one_to_one')
    rosters2={(mode,'native'):r for mode,r in rosters.items()}
    for mode,r in rosters.items():
        rosters2[(mode,'common')]=r.merge(common,on=KEYS,validate='one_to_one')
    # All rosters are written before targets are constructed.
    roster_hashes={}
    for (mode,sample),r in rosters2.items():
        path=out/f'{mode}_{sample}_roster_PRIVATE.csv'; r.to_csv(path,index=False)
        roster_hashes[path]=digest(path)
    native_labels={mode:target_table(p,r) for mode,r in rosters.items()}
    schedules=[]; predictions=[]
    for (mode,sample),r in rosters2.items():
        train_labels=native_labels[mode]
        for t in range(1995,2021):
            at=r.loc[r.year.eq(t)]
            train=mature_labels(train_labels,t)
            viable=len(at)>=50 and train.year.nunique()>=10
            schedules.append({'mode':mode,'sample':sample,'origin':t,'roster':len(at),
                              'mature_years':train.year.nunique(),'mature_rows':len(train),'viable':viable})
            if viable:
                f=make_scores(at,train,t); f['mode']=mode; f['sample']=sample
                predictions.append(f)
    sched=pd.DataFrame(schedules)
    # Same common test keys and dates for the two modes; nonpaired dates retained in native.
    good=sched.loc[sched['sample'].eq('common')&sched.viable].groupby('origin')['mode'].nunique()
    paired=set(good[good.eq(2)].index)
    scores=pd.concat(predictions,ignore_index=True)
    scores=scores.loc[scores['sample'].eq('native')|scores.year.isin(paired)].copy()
    require(not scores.duplicated(['mode','sample','method']+KEYS).any(),'Duplicate score keys')
    require(scores.latest_training_endpoint.lt(scores.year).all(),'Maturity check')
    require(scores.loc[scores['mode'].eq('main')&scores['sample'].eq('native'),'year'].nunique()==26,'Main calendar changed')
    path=out/'E02_fixed_scores_PRIVATE.csv'; scores.to_csv(path,index=False); score_hash=digest(path)
    sched.to_csv(out/'E02_benchmark_calendar.csv',index=False)
    print('Preflight: staged 35/35; reconstructed main roster hash PASS',flush=True)
    print('Rosters and scores frozen before evaluation:',len(scores),'score rows',flush=True)
    # Outcome join for evaluation occurs only after score file and selection weights frozen.
    labels={key:target_table(p,r) for key,r in rosters2.items()}
    results=[]
    for (mode,sample,t,method),f in scores.groupby(['mode','sample','year','method'],sort=False):
        y=labels[(mode,sample)]
        m=evaluate_group(f,y.loc[y.year.eq(t)])
        m.update(mode=mode,sample=sample); results.append(m)
    metrics=pd.DataFrame(results)
    summary=aggregate(metrics)
    metrics.to_csv(out/'E02_benchmark_by_origin.csv',index=False)
    summary.to_csv(out/'E02_benchmark_summary.csv',index=False)
    require(digest(path)==score_hash and all(digest(pth)==h for pth,h in roster_hashes.items()),'Frozen scores/rosters changed')
    verify_stage(previous,hashes)
    require(digest(old_roster)==meta['roster_sha256'],'Prior roster changed')
    try:
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        head='unavailable'
    (out/'metadata_PRIVATE.json').write_text(json.dumps({'experiment':'E02.4','git_head':head,'script_sha256':digest(Path(__file__)),
           'panel_sha256':digest(Path(__file__).with_name('panel.py')),'prior_roster_sha256':meta['roster_sha256'],
           'input_hashes':hashes,'scores_sha256':score_hash,'python':sys.version,'platform':platform.platform(),
           'numpy':np.__version__,'pandas':pd.__version__,'command':sys.argv},indent=2),encoding='utf-8')
    print('Native and paired origins:',sched.loc[sched.viable].groupby(['mode','sample']).origin.nunique().to_dict(),
          '; common paired origins:',len(paired))
    print('Evaluation groups:',len(metrics),'Model fitting: NONE')
    cols=['method','origins','mean_spearman','mean_lift','positive_lift_pct','defined_rank_pct','mean_stress_lift',
          'min_label_coverage_pct','min_selected_coverage_pct']
    print('\nMAIN NATIVE — FIXED RANKING BENCHMARKS (ALL ORIGINS)')
    a=summary.loc[summary['mode'].eq('main')&summary['sample'].eq('native')&summary.schedule.eq('all')]
    print(a.loc[a.kind.eq('ranking'),cols].round(3).to_string(index=False))
    print('\nMAIN NATIVE — ABSOLUTE BENCHMARKS')
    print(a.loc[a.kind.eq('absolute'),['method','origins','mean_MAE','mean_RMSE','mean_bias','mean_R2']].round(3).to_string(index=False))
    print('\nMAIN NATIVE — PRIMARY DISJOINT WINDOWS, RANKING LIFT (pp)')
    m=metrics.loc[metrics['mode'].eq('main')&metrics['sample'].eq('native')&metrics.kind.eq('ranking')&metrics.origin.isin(range(1995,2021,5))]
    print(m.pivot(index='origin',columns='method',values='lift').round(3).to_string())
    print('\nPAIRED RELEASE-LAG SENSITIVITY — COMMON FEATURE ROSTER')
    s=summary.loc[summary['sample'].eq('common')&summary.schedule.eq('all')&summary.kind.eq('ranking')]
    print(s[['mode']+cols].round(3).to_string(index=False))
    print('Postflight: staged 35/35, prior roster and frozen scores/rosters unchanged')
    print('Overall: PASS')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    ap.add_argument('--panel-run',type=Path)
    args=ap.parse_args()
    if args.self_test: self_test()
    else:
        if not args.panel_run: ap.error('--panel-run required')
        self_test()
        main(args.panel_run.resolve())
