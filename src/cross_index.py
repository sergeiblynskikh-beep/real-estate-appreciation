"""E04.1–4: frozen FHFA/Zillow panels, paired index agreement and fixed rules.
No data downloads. Private run artifacts only. No regression fits in this stage.
"""
import argparse
import json
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from panel import FEATURES_A, KEYS, build_panel, require
from benchmarks import (RANK_RULES, digest, verify_stage, target_table, mature_labels,
                        select_weights, constant, evaluate_group)
from local_models import load_inputs

SOURCES=('FHFA','Zillow')
MODES=('main','lag1')
TIERS=('momentum','A')
MINIMAL=('momentum_1y','reversal_1y','zero_excess')
PAIR_KEYS=['zip_code','year']
ZILLOW_FILE='Zip_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv'


def zillow_panel(raw,geo):
    """December only; preserve missing periods, no interpolation."""
    require({'RegionName','State'}.issubset(raw.columns),'Zillow schema')
    dates=[c for c in raw.columns if re.fullmatch(r'\d{4}-12-31',str(c)) and 2000<=int(c[:4])<=2025]
    require(sorted(dates)==[f'{y}-12-31' for y in range(2000,2026)],'December source dates')
    mn=raw.loc[raw.State.eq('MN'),['RegionName']+dates].copy()
    mn['zip_code']=mn.RegionName.astype('string').str.strip().str.zfill(5)
    mn=mn.loc[mn.zip_code.isin(geo.zip_code)].drop(columns='RegionName')
    require(not mn.zip_code.duplicated().any(),'Duplicate Zillow ZIP')
    a=mn.melt(id_vars='zip_code',var_name='date',value_name='hpi')
    a['year']=a.date.str[:4].astype(int)
    a['hpi']=pd.to_numeric(a.hpi,errors='raise')
    p=build_panel(a[['zip_code','year','hpi']],geo)
    p['source']='Zillow'
    return p


def roster(panel,mode,tier):
    """Observable features only, even if origin/end value subsequently missing."""
    lag=int(mode=='lag1')
    eligible=panel.roster_A if tier=='A' else np.isfinite(panel.past_growth_1y)
    r=panel.loc[eligible,KEYS+FEATURES_A].copy()
    r['feature_year']=r.year
    r['year']+=lag
    r=r.loc[r.year.le(2020)].sort_values(KEYS).reset_index(drop=True)
    require(not r.duplicated(KEYS).any(),'Duplicate roster')
    return r


def intersect(*frames):
    k=frames[0][PAIR_KEYS].copy()
    require(not k.duplicated().any(),'Duplicate intersection keys')
    for f in frames[1:]:
        k=k.merge(f[PAIR_KEYS],on=PAIR_KEYS,validate='one_to_one')
    return k.sort_values(PAIR_KEYS).reset_index(drop=True)


def restrict(r,k):
    return r.merge(k,on=PAIR_KEYS,validate='one_to_one').sort_values(KEYS).reset_index(drop=True)


def values_for_rules(test,train,tier,t):
    require(len(test)>0 and test.year.eq(t).all(),'Test origin')
    require(train.empty or train.endpoint_year.lt(t).all(),'Immature history')
    p=test.past_growth_1y.to_numpy(float)
    result={'momentum_1y':p-p.mean(),'reversal_1y':-(p-p.mean()),
            'zero_excess':np.zeros(len(test))}
    if tier=='A':
        p=test.past_growth_5y.to_numpy(float)
        result.update(momentum_5y=p-p.mean(),reversal_5y=-(p-p.mean()))
        if train.year.nunique()>=10:
            g=train.groupby('zip_code').e.agg(['sum','count'])
            result['historical_excess_shrunk']=(g['sum']/(g['count']+5)).reindex(test.zip_code).fillna(0).to_numpy()
    return result


def scores_for(test,train,tier,t):
    frames=[]
    for method,values in values_for_rules(test,train,tier,t).items():
        w,k,ties=select_weights(values)
        f=test[KEYS+['feature_year']].copy()
        f['method']=method; f['kind']='ranking'; f['score']=values
        f['selection_weight']=w; f['k']=k; f['boundary_tie_count']=ties
        f['constant_scores']=constant(values)
        f['training_rows']=len(train); f['training_years']=train.year.nunique()
        f['latest_training_endpoint']=int(train.endpoint_year.max()) if len(train) else -1
        frames.append(f)
    return pd.concat(frames,ignore_index=True)


def for_outcome(scores,panel_source):
    """Keep the predictor's frozen scores/selections; change only label key."""
    s=scores.copy()
    s['source']=panel_source
    return s


def evaluate_transfer(scores,labels,stress_train,outcome,paired=False):
    """Stress data from the OUTCOME source, not from the predictor."""
    s=for_outcome(scores,outcome)
    t=int(s.year.iloc[0])
    require(stress_train.empty or stress_train.endpoint_year.lt(t).all(),'Immature stress data')
    s['training_q10'],s['training_q90']=np.quantile(stress_train.g,[.1,.9]) if len(stress_train) else (np.nan,np.nan)
    m=evaluate_group(s,labels)
    m.update(predictor_source=scores.source.iloc[0],outcome_source=outcome,
             evaluation='both_observed' if paired else 'available',
             stress_training_rows=len(stress_train),stress_training_years=stress_train.year.nunique(),
             stress_resolved=bool(np.isfinite(m['stress_lift'])),
             usable=m['observed']>=50 and np.isfinite(m['lift']))
    return m


def realized_agreement(f,z):
    """Outcome agreement conditional on both observed; not a forecast score."""
    a=f[PAIR_KEYS+['g']].merge(z[PAIR_KEYS+['g']],on=PAIR_KEYS,validate='one_to_one',suffixes=('_f','_z'))
    require(len(a)==len(f)==len(z),'Realized comparison keys')
    both=a.dropna(subset=['g_f','g_z'])
    x,y=both.g_f.to_numpy(),both.g_z.to_numpy()
    rank=np.nan; overlap=np.nan
    if len(both):
        if not constant(x) and not constant(y):
            rank=float(pd.Series(x).rank().corr(pd.Series(y).rank()))
            wx,k,_=select_weights(x); wy,_,_=select_weights(y)
            overlap=float(np.minimum(wx,wy).sum()/k)
    return dict(origin=int(a.year.iloc[0]),roster=len(a),both_observed=len(both),
                both_coverage_pct=100*len(both)/len(a),realized_spearman=rank,
                realized_top_overlap_pct=100*overlap,
                mean_FHFA_growth=float(x.mean()) if len(x) else np.nan,
                mean_Zillow_growth=float(y.mean()) if len(y) else np.nan,
                mean_FHFA_minus_Zillow=float((x-y).mean()) if len(x) else np.nan,
                mean_abs_difference=float(np.abs(x-y).mean()) if len(x) else np.nan)


def mask_labels(y,observed_keys):
    z=y.copy()
    use=z[PAIR_KEYS].merge(observed_keys.assign(_keep=True),on=PAIR_KEYS,how='left',validate='one_to_one')['_keep'].eq(True)
    z['g']=z.g.where(use.to_numpy())
    z['label_available']=np.isfinite(z.g)
    z['M']=z.groupby(['source','market','year'])['g'].transform('mean')
    z['e']=z.g-z.M
    return z


def self_test():
    geo=pd.DataFrame({'zip_code':['55001','55002','55003'],'latitude':[45.,45.,45.],
                      'longitude':[-93.,-93.,-93.],'distance_minneapolis':[1.,2.,3.],
                      'distance_st_paul':[3.,2.,1.],'distance_min':[1.,2.,1.]})
    raw=pd.DataFrame({'RegionName':[55001,55002,55003,55001],'State':['MN','MN','MN','WI']})
    for y in range(2000,2026):
        raw[f'{y}-12-31']=[100*(1.02**(y-2000)),100*(1.03**(y-2000)),100*(1.04**(y-2000)),1]
    raw.loc[0,'2003-12-31']=np.nan
    raw.loc[1,'2025-12-31']=np.nan
    p=zillow_panel(raw,geo)
    r=roster(p,'main','momentum')
    require(not ((r.zip_code=='55001')&(r.year==2004)).any(),'Nonexact lag')
    require(((r.zip_code=='55002')&(r.year==2020)).any(),'Endpoint removed roster')
    y=target_table(p,r)
    t=r.loc[r.year.eq(2020)]
    tr=mature_labels(y,2020)
    s=scores_for(t,tr,'momentum',2020)
    m=s.loc[s.method.eq('momentum_1y')]
    label=y.loc[y.year.eq(2020)]
    res=evaluate_transfer(m,label,tr,'Zillow')
    require(res['missing']==1 and res['roster']==3,'Missing outcome not preserved')
    first=r.loc[r.year.eq(2001)]
    no_train=tr.iloc[:0]
    s0=scores_for(first,no_train,'momentum',2001)
    require(len(s0)==3*len(first),'Fixed rule needs no training')
    f=for_outcome(m,'FHFA')
    require(np.array_equal(f.selection_weight,m.selection_weight),'Cross-index reselection')
    a=realized_agreement(label,label)
    require(np.isclose(a['realized_spearman'],1) and np.isclose(a['realized_top_overlap_pct'],100),'Identical outcome agreement')
    raw2=raw.copy(); raw2.loc[:, '2025-12-31']=9999.
    p2=zillow_panel(raw2,geo)
    pd.testing.assert_frame_equal(r,roster(p2,'main','momentum'))
    rlag=roster(p,'lag1','momentum')
    require(rlag.feature_year.eq(rlag.year-1).all(),'Lag timing')
    require(len(intersect(r,rlag))<=len(r),'Intersection')
    keep=label.loc[label.label_available,PAIR_KEYS].iloc[:1]
    require(mask_labels(label,keep).label_available.sum()==1,'Matched observed labels')
    print('Synthetic tests: December/State filter, exact lag, future endpoint isolation, no-training fixed rules, frozen cross-source selection, paired outcome agreement PASS')


def main(panel_run,benchmark_run,history_run):
    fh,geo,_,_,old,_,hashes,expected=load_inputs(panel_run,benchmark_run,history_run)
    stage=panel_run/'frozen'
    matches=list(stage.rglob(ZILLOW_FILE))
    require(len(matches)==1 and ZILLOW_FILE in hashes,'Missing/ambiguous frozen Zillow file')
    z=zillow_panel(pd.read_csv(matches[0],dtype={'RegionName':str}),geo)
    require(len(z)==3851 and z.zip_code.nunique()==149,'Zillow panel count does not match D01/E01')
    require(len(fh)==6340 and fh.zip_code.nunique()==145,'FHFA panel count')
    require(len(set(fh.zip_code)&set(z.zip_code))==145,'Source geography overlap')
    panels={'FHFA':fh,'Zillow':z}
    out=Path(tempfile.mkdtemp(prefix='E04_transfer_')).resolve()
    print('Private run directory:',out,flush=True)
    print('Annual panel counts: FHFA',len(fh),'Zillow',len(z),'; ZIPs 145/149; overlap 145')
    native={(tier,mode,src):roster(panels[src],mode,tier) for tier in TIERS for mode in MODES for src in SOURCES}
    rosters={}; rh={}
    for tier in TIERS:
        both_timing=intersect(*(native[(tier,m,s)] for m in MODES for s in SOURCES))
        for mode in MODES:
            common=intersect(*(native[(tier,mode,s)] for s in SOURCES))
            for src in SOURCES:
                r=native[(tier,mode,src)]
                for sample,rr in [('native',r),('common',restrict(r,common)),('common_timing',restrict(r,both_timing))]:
                    rosters[(tier,mode,sample,src)]=rr
                    p=out/f'{tier}_{mode}_{sample}_{src}_roster_PRIVATE.csv'
                    rr.to_csv(p,index=False); rh[p]=digest(p)
    # Native training targets are only consumed after strict maturity filter.
    train_targets={k:target_table(panels[k[2]],r) for k,r in native.items()}
    records=[]; schedules=[]
    for (tier,mode,sample,src),r in rosters.items():
        t0=int(r.year.min()) if len(r) else 2021
        for t in range(t0,2021):
            test=r.loc[r.year.eq(t)]
            tr=mature_labels(train_targets[(tier,mode,src)],t)
            schedules.append(dict(tier=tier,mode=mode,sample=sample,predictor_source=src,origin=t,
                                  roster=len(test),mature_years=tr.year.nunique(),mature_rows=len(tr),
                                  forecast_viable=len(test)>=50,
                                  fit_feasible=tier=='A' and len(test)>=50 and tr.year.nunique()>=10))
            if len(test)<50: continue
            f=scores_for(test,tr,tier,t)
            f['tier']=tier; f['mode']=mode; f['sample']=sample
            records.append(f)
    scores=pd.concat(records,ignore_index=True)
    gkeys=['tier','mode','sample','method']+KEYS
    require(not scores.duplicated(gkeys).any(),'Duplicate frozen scores')
    path=out/'E04_fixed_scores_PRIVATE.csv'; scores.to_csv(path,index=False); sh=digest(path)
    print('Frozen fixed scores:',len(scores),'rows;',scores.groupby(['tier','mode','sample','source','year','method']).ngroups,'groups',flush=True)
    # Reconcile all E02 A native fixed ranking groups, including history shrink.
    old=old.loc[old['sample'].eq('native')&old.method.isin(RANK_RULES)]
    cur=scores.loc[scores.tier.eq('A')&scores['sample'].eq('native')&scores.source.eq('FHFA')]
    k=['mode','method']+KEYS
    cmp=old[k+['score','selection_weight']].merge(cur[k+['score','selection_weight']],on=k,how='left',validate='one_to_one',suffixes=('_old','_new'))
    require(len(cmp)==len(old) and np.allclose(cmp.score_old,cmp.score_new,rtol=1e-9,atol=1e-9),'E02 fixed score parity')
    require(np.allclose(cmp.selection_weight_old,cmp.selection_weight_new,rtol=0,atol=1e-12),'E02 selection parity')
    print('E02 native A ranking parity:',len(cmp),'rows;',old.groupby(['mode','year','method']).ngroups,'groups',flush=True)
    # Evaluation keys are frozen before attaching each outcome.
    labels={}
    for (tier,mode,sample,src),r in rosters.items():
        labels[(tier,mode,sample,src)]=target_table(panels[src],r)
    agr=[]; overlap=[]; metrics=[]
    for (tier,mode,sample),f in scores.groupby(['tier','mode','sample']):
        for t,g in f.groupby('year'):
            paired=sample!='native'
            pair_targets={}
            both_keys=None
            if paired:
                for src in SOURCES:
                    y=labels[(tier,mode,sample,src)]
                    pair_targets[src]=y.loc[y.year.eq(t)]
                require(set(pair_targets['FHFA'].zip_code)==set(pair_targets['Zillow'].zip_code),'Paired roster keys')
                row=realized_agreement(pair_targets['FHFA'],pair_targets['Zillow'])
                agr.append(dict(tier=tier,mode=mode,sample=sample,**row))
                both_keys=intersect(*(y.loc[y.label_available] for y in pair_targets.values()))
                for method,bm in g.groupby('method'):
                    a=bm.loc[bm.source.eq('FHFA')]; b=bm.loc[bm.source.eq('Zillow')]
                    if a.empty or b.empty: continue
                    jj=a[PAIR_KEYS+['selection_weight','score']].merge(b[PAIR_KEYS+['selection_weight','score']],on=PAIR_KEYS,validate='one_to_one',suffixes=('_f','_z'))
                    require(len(jj)==len(a)==len(b),'Predictor comparison keys')
                    rho=np.nan if constant(jj.score_f) or constant(jj.score_z) else float(jj.score_f.rank().corr(jj.score_z.rank()))
                    overlap.append(dict(tier=tier,mode=mode,sample=sample,origin=t,method=method,
                        score_spearman=rho,score_top_overlap_pct=100*np.minimum(jj.selection_weight_f,jj.selection_weight_z).sum()/a.k.iloc[0]))
            for (src,method),sf in g.groupby(['source','method']):
                for outcome in SOURCES if paired else (src,):
                    y=labels[(tier,mode,sample,outcome)]
                    y=y.loc[y.year.eq(t)]
                    tr=mature_labels(train_targets[(tier,mode,outcome)],t)
                    row=evaluate_transfer(sf,y,tr,outcome)
                    metrics.append(dict(tier=tier,mode=mode,sample=sample,**row))
                    if paired:
                        row=evaluate_transfer(sf,mask_labels(y,both_keys),tr,outcome,paired=True)
                        metrics.append(dict(tier=tier,mode=mode,sample=sample,**row))
    m=pd.DataFrame(metrics)
    a=pd.DataFrame(agr); ov=pd.DataFrame(overlap); cal=pd.DataFrame(schedules)
    summary=[]
    for key,g in m.groupby(['tier','mode','sample','predictor_source','outcome_source','evaluation','method']):
        # Do not silently average away failed/undefined origins.
        u=g.loc[g.usable]
        summary.append(dict(zip(['tier','mode','sample','predictor_source','outcome_source','evaluation','method'],key),
            scheduled=len(g),usable=len(u),mean_spearman=u.spearman.mean(),mean_lift=u.lift.mean(),
            positive_lift_pct=100*g.lift.gt(1e-10).where(g.usable,False).sum()/len(g),
            defined_rank_pct=100*(g.spearman.notna()&g.usable).sum()/len(g),
            min_full_coverage=g.label_coverage_pct.min(),min_selected_coverage=g.selected_coverage_pct.min(),
            min_distinct_selected_coverage=g.selected_distinct_coverage_pct.min(),
            stress_resolved_origins=int(g.stress_resolved.sum()),mean_stress_lift=g.stress_lift.mean()))
    su=pd.DataFrame(summary)
    fit=cal.loc[cal.tier.eq('A')&cal['sample'].eq('common')].pivot(index=['mode','origin'],columns='predictor_source',values='fit_feasible').reset_index()
    fit['both_fit_feasible']=fit['FHFA'].fillna(False)&fit['Zillow'].fillna(False)
    for name,f in [('metrics',m),('summary',su),('realized_agreement',a),('score_overlap',ov),('calendar',cal),('fit_feasibility',fit)]:
        f.to_csv(out/f'E04_{name}.csv',index=False)
    require(digest(path)==sh and all(digest(p)==v for p,v in rh.items()),'New frozen artifact changed')
    require(all(digest(p)==v for p,v in expected.items()),'Prior artifact changed')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps(dict(experiment='E04.1-4',git_head=head,
        script_sha256=digest(Path(__file__)),scores_sha256=sh,input_hashes=hashes,
        roster_hashes={p.name:v for p,v in rh.items()},python=sys.version,platform=platform.platform(),
        command=sys.argv),indent=2),encoding='utf-8')
    print('\nNATIVE AND COMMON CALENDAR')
    print(cal.loc[cal.forecast_viable].groupby(['tier','mode','sample','predictor_source']).agg(
        origins=('origin','size'),first=('origin','min'),last=('origin','max'),min_roster=('roster','min')).to_string())
    print('\nMAIN COMMON — REALIZED INDEX AGREEMENT')
    x=a.loc[a['mode'].eq('main')&a['sample'].eq('common')]
    print(x.groupby('tier').agg(origins=('origin','size'),mean_rank=('realized_spearman','mean'),
        mean_top_overlap_pct=('realized_top_overlap_pct','mean'),min_both_coverage=('both_coverage_pct','min'),
        mean_FHFA_growth=('mean_FHFA_growth','mean'),mean_Zillow_growth=('mean_Zillow_growth','mean'),
        mean_abs_difference=('mean_abs_difference','mean')).round(3).to_string())
    print('\nMAIN COMMON — FIXED RULES (AVAILABLE OUTCOMES)')
    cols=['tier','predictor_source','outcome_source','method','scheduled','usable','mean_spearman','mean_lift',
        'positive_lift_pct','min_full_coverage','min_selected_coverage','stress_resolved_origins','mean_stress_lift']
    print(su.loc[su['mode'].eq('main')&su['sample'].eq('common')&su.evaluation.eq('available'),cols].round(3).to_string(index=False))
    print('\nMOMENTUM — COMMON TIMING, FOUR DIRECTIONS')
    cols=['mode','predictor_source','outcome_source','evaluation','scheduled','usable','mean_spearman','mean_lift','min_selected_coverage']
    print(su.loc[su.tier.eq('momentum')&su['sample'].eq('common_timing')&su.method.eq('momentum_1y'),cols].round(3).to_string(index=False))
    print('\nA — COMMON MATCHED FIT FEASIBILITY')
    print(fit.loc[fit.both_fit_feasible].to_string(index=False))
    print('Both-source fit origins by timing:',fit.groupby('mode')['both_fit_feasible'].sum().to_dict())
    print('Evaluation groups:',len(m),' ; no model fits in this stage')
    print('Postflight: prior inputs, ledgers and new frozen scores/rosters unchanged')
    print('Overall: PASS (execution only)')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('panel-run','benchmark-run','history-run'): ap.add_argument('--'+name,type=Path)
    a=ap.parse_args()
    self_test()
    if not a.self_test:
        if not all([a.panel_run,a.benchmark_run,a.history_run]): ap.error('Three run directories required')
        main(a.panel_run.resolve(),a.benchmark_run.resolve(),a.history_run.resolve())
