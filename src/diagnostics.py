"""E02.6: reconcile saved scores and apply retrospective research gates.
No model fit. Run --self-test, then --panel-run, --benchmark-run, --history-run.
Only aggregate terminal output should leave the private execution environment.
"""
import argparse
import json
import math
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from panel import KEYS, build_panel, geography, require
from benchmarks import (ABS_RULES, RANK_RULES, digest, verify_stage, freeze_roster,
                        target_table, select_weights, evaluate_group)

GROUP = ['mode','sample','origin','method']
MODEL_NAMES = ('C_rows','A_C_years','A_latest10','A_full')
BLOCKS = (5,7,10)
SEED = 21
DRAWS = 10000
TOL = 1e-10


def block_interval(origins, values, block, draws=DRAWS):
    """Noncircular moving blocks of consecutive annual cross-section results.
    Descriptive percentile interval, not independent-ZIP inference.
    """
    t=np.asarray(origins,int); x=np.asarray(values,float)
    if len(t)<2*block or not np.isfinite(x).all() or not np.all(np.diff(t)==1):
        return np.nan,np.nan
    rng=np.random.default_rng(SEED)
    starts=rng.integers(0,len(x)-block+1,size=(draws,math.ceil(len(x)/block)))
    idx=(starts[:,:,None]+np.arange(block)).reshape(draws,-1)[:,:len(x)]
    lo,hi=np.quantile(x[idx].mean(axis=1),[.05,.95])
    return float(lo),float(hi)


def window_rows(f, value, label):
    """Fixed five-year offsets, each with leave-one-window-out sensitivity."""
    rows=[]
    for offset in range(5):
        x=f.loc[(f.origin-1995)%5==offset].sort_values('origin')
        y=x[value].to_numpy(float)
        finite=np.isfinite(y).all() and len(y)>0
        loo=(y.sum()-y)/(len(y)-1) if finite and len(y)>1 else np.array([np.nan])
        rows.append({'offset':offset,'metric':label,'windows':len(y),
                     'mean':float(y.mean()) if finite else np.nan,
                     'positive_windows':int(np.sum(y>TOL)),
                     'loo_min':float(np.min(loo)) if np.isfinite(loo).all() else np.nan,
                     'loo_max':float(np.max(loo)) if np.isfinite(loo).all() else np.nan,
                     'usable_floor':len(y)>=4 and finite and x.observed.ge(50).all()})
    return rows


def reconcile_scores(path, previous_metrics, rosters, targets, rate_map):
    s=pd.read_csv(path,dtype={'zip_code':str},float_precision='round_trip')
    old=pd.read_csv(previous_metrics,float_precision='round_trip')
    require(not s.duplicated(['mode','sample','method']+KEYS).any(),'Duplicate score keys')
    require(not old.duplicated(GROUP).any(),'Duplicate metric groups')
    results=[]
    for (mode,sample,t,method),g in s.groupby(['mode','sample','year','method'],sort=False):
        r=rosters[(mode,sample)]
        r=r.loc[r.year.eq(t)]
        require(len(g)==len(r) and set(g.zip_code)==set(r.zip_code),'Frozen roster mismatch')
        require(g.feature_year.eq(t-(mode=='lag1')).all(),'Feature year mismatch')
        w,k,ties=select_weights(g.score)
        require(np.allclose(w,g.selection_weight,rtol=0,atol=1e-12),'Saved selection differs')
        require(g.k.eq(k).all() and g.boundary_tie_count.eq(ties).all(),'Selection metadata differs')
        y=targets[(mode,sample)]
        m=evaluate_group(g,y.loc[y.year.eq(t)])
        # For original and lagged feature timing use the corresponding reference-year rate change.
        rate=rate_map.get((mode,sample,int(t)),np.nan)
        m.update(mode=mode,sample=sample,rate_change_1y=rate)
        results.append(m)
    new=pd.DataFrame(results)
    check=new.merge(old,on=GROUP,suffixes=('_new','_old'),how='outer',validate='one_to_one',indicator=True)
    require(check._merge.eq('both').all() and len(new)==len(old),'Saved evaluation group mismatch')
    compared=0
    for col in sorted(set(new.columns)&set(old.columns)-set(GROUP)):
        a,b=check[col+'_new'],check[col+'_old']
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            require(np.allclose(a.to_numpy(float),b.to_numpy(float),rtol=1e-9,atol=1e-9,equal_nan=True),
                    'Saved metric differs: '+col)
        else:
            require(a.fillna('<NA>').eq(b.fillna('<NA>')).all(),'Saved field differs: '+col)
        compared+=len(check)
    return new,compared


def paired_candidates(f,b,metric,maximize):
    """All benchmark candidates evaluated on exactly the model's origin schedule."""
    dates=set(f.origin)
    rows=[]
    for method,g in b.groupby('method'):
        z=g.loc[g.origin.isin(dates)].sort_values('origin')
        if set(z.origin)!=dates or z[metric].isna().any(): continue
        p=f.merge(z,on='origin',suffixes=('_candidate','_benchmark'),validate='one_to_one')
        for col in ('roster','observed','missing'):
            require(p[col+'_candidate'].eq(p[col+'_benchmark']).all(),'Paired population count mismatch')
        rows.append((float(z[metric].mean()),method,p))
    require(bool(rows),'No paired benchmark')
    rows.sort(key=lambda r:((-r[0] if maximize else r[0]),r[1]))
    return rows


def diagnose(metrics):
    gates=[]; windows=[]; intervals=[]; regimes=[]; pairs=[]
    for (mode,sample),pop in metrics.groupby(['mode','sample']):
        rankbench=pop.loc[pop.method.isin(RANK_RULES[:-1])]
        absbench=pop.loc[pop.method.isin(ABS_RULES)]
        for method,f in pop.groupby('method'):
            f=f.sort_values('origin').copy()
            if method in ABS_RULES: continue
            is_model=method in MODEL_NAMES
            n=len(f)
            defined=f.spearman.notna().mean()
            lift=float(f.lift.mean())
            rho=float(f.spearman.mean())
            stress=float(f.stress_lift.mean())
            w=window_rows(f,'lift','lift')
            for row in w: windows.append(dict(mode=mode,sample=sample,method=method,**row))
            for block in BLOCKS:
                lo,hi=block_interval(f.origin,f.lift,block)
                intervals.append(dict(mode=mode,sample=sample,method=method,block=block,
                                      origins=n,lower90=lo,upper90=hi))
            group_specs=[('rising_rates',f.rate_change_1y.gt(0)),('falling_rates',f.rate_change_1y.lt(0)),
                         ('unchanged_rates',f.rate_change_1y.eq(0)),('unknown_rates',f.rate_change_1y.isna()),
                         ('positive_market',f.market_growth.gt(0)),('negative_market',f.market_growth.lt(0)),
                         ('flat_market',f.market_growth.eq(0))]
            rg={}
            for name,mask in group_specs:
                z=f.loc[mask]
                row=dict(mode=mode,sample=sample,method=method,regime=name,origins=len(z),
                         mean_lift=z.lift.mean(),mean_spearman=z.spearman.mean(),mean_stress_lift=z.stress_lift.mean())
                rg[name]=row; regimes.append(row)
            usable=[row for row in w if row['usable_floor']]
            # Main offset is fixed; other usable offsets are sensitivity, not independent confirmations.
            window_gate=bool(w[0]['usable_floor'] and all(row['loo_min']>TOL for row in usable))
            rate_gate=all(rg[q]['origins']>=2 and rg[q]['mean_lift']>TOL
                          for q in ('rising_rates','falling_rates'))
            lo5,hi5=block_interval(f.origin,f.lift,5)
            row=dict(mode=mode,sample=sample,method=method,origins=n,mean_spearman=rho,
                     mean_lift=lift,positive_lift_pct=100*f.lift.gt(TOL).mean(),
                     defined_rank_pct=100*defined,mean_stress_lift=stress,
                     min_full_coverage=f.label_coverage_pct.min(),
                     min_selected_coverage=f.selected_coverage_pct.min(),
                     min_distinct_selected_coverage=f.selected_distinct_coverage_pct.min(),
                     min_roster=int(f.roster.min()),latest_origin=int(f.origin.max()),
                     latest_roster=int(f.roster.iloc[-1]),
                     historical_origins_ge132=int(f.roster.ge(132).sum()),
                     stress_sign_reversals=int((f.lift.gt(TOL)&~f.stress_lift.gt(TOL)).sum()),
                     rank_gate=bool(rho>=.20),lift_gate=bool(lift>=2),
                     consistency_gate=bool(f.lift.gt(TOL).mean()>=.70),
                     defined_gate=bool(defined>=.90),
                     full_coverage_gate=bool(f.label_coverage_pct.min()>=95),
                     selected_coverage_gate=bool(f.selected_coverage_pct.min()>=95 and
                                                f.selected_distinct_coverage_pct.min()>=95),
                     latest_coverage_gate=bool(f.origin.max()==2020 and f.roster.iloc[-1]>=132),
                     stress_gate=bool(stress>TOL and not (f.lift.gt(TOL)&~f.stress_lift.gt(TOL)).any()),
                     disjoint_gate=window_gate,rate_gate=rate_gate,
                     interval_gate=bool(np.isfinite(lo5) and lo5>TOL),
                     best_rank_rule='',extra_lift=np.nan,delta_rank=np.nan,incremental_gate=not is_model,
                     best_abs_rule='',candidate_MAE=np.nan,benchmark_MAE=np.nan,
                     absolute_improvement_pct=np.nan,delta_RMSE=np.nan,positive_MAE_skill_pct=np.nan,
                     absolute_screen_pass=False)
            if is_model:
                for val,base,z in paired_candidates(f,rankbench,'lift',True):
                    pairs.append(dict(mode=mode,sample=sample,method=method,kind='ranking',benchmark=base,
                                      origins=n,delta_lift=(z.lift_candidate-z.lift_benchmark).mean(),
                                      delta_spearman=(z.spearman_candidate-z.spearman_benchmark).mean()))
                val,base,z=paired_candidates(f,rankbench,'lift',True)[0]
                row.update(best_rank_rule=base,extra_lift=lift-val,
                           delta_rank=rho-z.spearman_benchmark.mean(),
                           incremental_gate=bool(lift-val>=1 and rho>=z.spearman_benchmark.mean()))
                for val,base,z in paired_candidates(f,absbench,'MAE',False):
                    pairs.append(dict(mode=mode,sample=sample,method=method,kind='absolute',benchmark=base,
                                      origins=n,delta_MAE=(z.MAE_candidate-z.MAE_benchmark).mean(),
                                      delta_RMSE=(z.RMSE_candidate-z.RMSE_benchmark).mean()))
                val,base,z=paired_candidates(f,absbench,'MAE',False)[0]
                improvement=100*(1-f.MAE.mean()/val) if val>0 else np.nan
                delta_rmse=float((z.RMSE_candidate-z.RMSE_benchmark).mean())
                win=100*z.MAE_candidate.lt(z.MAE_benchmark).mean()
                row.update(best_abs_rule=base,candidate_MAE=f.MAE.mean(),benchmark_MAE=val,
                           absolute_improvement_pct=improvement,delta_RMSE=delta_rmse,
                           positive_MAE_skill_pct=win,absolute_screen_pass=bool(improvement>=10 and delta_rmse<=0 and win>=70))
                skill=f[['origin','observed']].merge(z[['origin','MAE_benchmark','MAE_candidate']],on='origin',validate='one_to_one')
                skill['MAE_skill']=skill.MAE_benchmark-skill.MAE_candidate
                for r in window_rows(skill,'MAE_skill','MAE_skill'):
                    windows.append(dict(mode=mode,sample=sample,method=method,**r))
            screen=['rank_gate','lift_gate','consistency_gate','defined_gate','full_coverage_gate',
                    'selected_coverage_gate','latest_coverage_gate','stress_gate','disjoint_gate',
                    'rate_gate','interval_gate','incremental_gate']
            row['ranking_screen_pass']=all(row[key] for key in screen)
            row['failed_ranking_gates']=';'.join(key for key in screen if not row[key])
            row['operational_use']='NO-GO: retrospective; independent and prospective evidence absent'
            gates.append(row)
    return tuple(pd.DataFrame(x) for x in (gates,windows,intervals,regimes,pairs))


def self_test():
    t=np.arange(1995,2021); x=np.full(len(t),3.)
    require(block_interval(t,x,5,100)==(3.,3.),'Constant block test')
    require(np.isnan(block_interval(t[:5],x[:5],5,100)[0]),'Insufficient blocks test')
    require(np.isnan(block_interval([1995,1997,1998,1999]*3,[1.]*12,5,100)[0]),'Nonconsecutive test')
    f=pd.DataFrame({'origin':t,'observed':100,'lift':x})
    w=window_rows(f,'lift','lift')
    require([r['windows'] for r in w]==[6,5,5,5,5] and all(r['loo_min']==3 for r in w),'Offset test')
    cols={'origin':t,'roster':140,'observed':140,'missing':0,'lift':2.}
    a=pd.DataFrame(cols)
    b=pd.concat([a.assign(method='a',lift=1.),a.assign(method='b',lift=3.)])
    require(paired_candidates(a,b,'lift',True)[0][1]=='b','Paired benchmark test')
    print('Synthetic tests: block intervals, insufficient/gapped origins, disjoint offsets, paired hurdle PASS')


def main(panel_run,benchmark_run,history_run):
    pmeta=json.loads((panel_run/'run_metadata_PRIVATE.json').read_text(encoding='utf-8'))
    bmeta=json.loads((benchmark_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    hmeta=json.loads((history_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require((pmeta['experiment'],bmeta['experiment'],hmeta['experiment'])==('E02.1','E02.4','E02.5'),'Wrong previous runs')
    hashes=pmeta['input_hashes']
    require(hashes==bmeta['input_hashes']==hmeta['input_hashes'],'Different source vintages')
    bp=benchmark_run/'E02_fixed_scores_PRIVATE.csv'; hp=history_run/'E02_linear_scores_PRIVATE.csv'
    require(digest(bp)==bmeta['scores_sha256']==hmeta['benchmark_scores_sha256'],'Benchmark ledger changed')
    require(digest(hp)==hmeta['scores_sha256'],'Model ledger changed')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    prior_roster=panel_run/'FHFA_A_roster_PRIVATE.csv'
    require(digest(prior_roster)==pmeta['roster_sha256']==bmeta['prior_roster_sha256'],'Panel roster changed')
    stage=panel_run/'frozen'
    geo=geography(pd.read_csv(stage/'2025_Gaz_zcta_national.zip',sep='|',compression='zip',dtype={'GEOID':str}))
    p=build_panel(pd.read_csv(stage/'hpi_at_zip5.csv',dtype={'zip_code':str}),geo)
    require(len(geo)==155 and len(p)==6340 and p.roster_A.sum()==5556,'Panel dimensions')
    native={mode:freeze_roster(p,lag) for mode,lag in [('main',0),('lag1',1)]}
    common=native['main'][KEYS].merge(native['lag1'][KEYS],on=KEYS,validate='one_to_one')
    rosters={(mode,'native'):r for mode,r in native.items()}
    rosters.update({(mode,'common'):r.merge(common,on=KEYS,validate='one_to_one') for mode,r in native.items()})
    targets={key:target_table(p,r) for key,r in rosters.items()}
    raw=pd.read_csv(hp,dtype={'zip_code':str},float_precision='round_trip')
    rates={}
    for (mode,sample,t),g in raw.groupby(['mode','sample','year']):
        require(g.mortgage_rate_change_1y.dropna().nunique()<=1,'Noncommon rate')
        rates[(mode,sample,int(t))]=g.mortgage_rate_change_1y.mean()
    bm,nb=reconcile_scores(bp,benchmark_run/'E02_benchmark_by_origin.csv',rosters,targets,rates)
    hm,nh=reconcile_scores(hp,history_run/'E02_linear_by_origin.csv',rosters,targets,rates)
    require(len(bm)==1010 and len(hm)==238,'Unexpected evaluation counts')
    require(len(raw)==33608,'Unexpected model score count')
    m=pd.concat([bm,hm],ignore_index=True)
    gates,windows,intervals,regimes,pairs=diagnose(m)
    out=Path(tempfile.mkdtemp(prefix='E02_diagnostics_')).resolve()
    print('Private run directory:',out,flush=True)
    for name,f in [('reconciled_metrics',m),('gates',gates),('windows',windows),
                   ('block_intervals',intervals),('regimes',regimes),('paired_benchmarks',pairs)]:
        f.to_csv(out/f'E02_{name}.csv',index=False)
    # Requested per-origin benchmark/history plot. No private ZIP identifiers.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(12,6))
    for name in ['momentum_1y','A_full','A_latest10']:
        g=m.loc[m['mode'].eq('main')&m['sample'].eq('native')&m.method.eq(name)].sort_values('origin')
        ax.plot(g.origin,g.lift,marker='o',label=name)
    ax.axhline(0,color='gray',linewidth=1); ax.set(xlabel='Prediction origin',ylabel='Top-fifth lift (pp)',
        title='FHFA five-year retrospective ranking — main native')
    ax.legend(); fig.tight_layout(); fig.savefig(out/'E02_lift_by_origin.png',dpi=150); plt.close(fig)
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    require(digest(bp)==bmeta['scores_sha256'] and digest(hp)==hmeta['scores_sha256'] and
            digest(prior_roster)==pmeta['roster_sha256'],'Prior artifact modified')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps({'experiment':'E02.6','git_head':head,
          'script_sha256':digest(Path(__file__)),'input_hashes':hashes,'benchmark_scores_sha256':digest(bp),
          'linear_scores_sha256':digest(hp),'python':sys.version,'platform':platform.platform(),
          'seed':SEED,'block_lengths':BLOCKS,'draws':DRAWS,'command':sys.argv},indent=2),encoding='utf-8')
    print('Reconciled groups: benchmarks',len(bm),'models',len(hm),'field comparisons',nb+nh)
    print('Score/roster/selection keys: PASS; no fitting')
    print('\nMAIN NATIVE — RANKING GATES')
    main=gates.loc[gates['mode'].eq('main')&gates['sample'].eq('native')]
    cols=['method','origins','mean_spearman','mean_lift','mean_stress_lift','stress_sign_reversals',
          'min_roster','latest_roster','ranking_screen_pass','failed_ranking_gates']
    print(main[cols].round(3).to_string(index=False))
    print('\nMAIN NATIVE — PAIRED MODEL HURDLES')
    print(main.loc[main.method.isin(MODEL_NAMES),['method','origins','best_rank_rule','extra_lift','delta_rank',
          'best_abs_rule','candidate_MAE','benchmark_MAE','absolute_improvement_pct','delta_RMSE',
          'positive_MAE_skill_pct','absolute_screen_pass']].round(3).to_string(index=False))
    print('\nMAIN NATIVE — DISJOINT OFFSETS')
    relevant=['momentum_1y','A_full','A_latest10']
    z=windows.loc[windows['mode'].eq('main')&windows['sample'].eq('native')&windows.method.isin(relevant)&windows.metric.eq('lift')]
    print(z[['method','offset','windows','mean','positive_windows','loo_min','loo_max','usable_floor']].round(3).to_string(index=False))
    print('\nMAIN NATIVE — RATE AND MARKET REGIMES')
    z=regimes.loc[regimes['mode'].eq('main')&regimes['sample'].eq('native')&regimes.method.isin(relevant)]
    print(z[['method','regime','origins','mean_lift','mean_spearman','mean_stress_lift']].round(3).to_string(index=False))
    print('\nMAIN NATIVE — MOVING BLOCK LIFT INTERVALS (RETROSPECTIVE)')
    z=intervals.loc[intervals['mode'].eq('main')&intervals['sample'].eq('native')&intervals.method.isin(relevant)]
    print(z[['method','block','origins','lower90','upper90']].round(3).to_string(index=False))
    print('\nALL TIMING/ROSTER VARIANTS — SCREEN COUNTS')
    print(gates.groupby(['mode','sample'])[['ranking_screen_pass','absolute_screen_pass']].sum().to_string())
    print('Postflight: frozen inputs and previous scores/roster unchanged')
    print('Overall: PASS (execution only, not predictive approval)')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('panel-run','benchmark-run','history-run'):
        ap.add_argument('--'+name,type=Path)
    a=ap.parse_args()
    self_test()
    if not a.self_test:
        if not all([a.panel_run,a.benchmark_run,a.history_run]): ap.error('All three run paths required')
        main(a.panel_run.resolve(),a.benchmark_run.resolve(),a.history_run.resolve())
