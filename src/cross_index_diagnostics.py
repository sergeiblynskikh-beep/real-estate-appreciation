"""E04.5: reconcile cross-index scores, apply temporal gates and thin fit controls.
Private run inputs/outputs only; no downloads, tuning or operational forecasts.
From the same working directory as E04.1–4, supply --cross-run alone to
reuse the three input paths recorded in that run. Explicit paths still work.
"""
import argparse
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from panel import KEYS, require
from benchmarks import RANK_RULES, digest, verify_stage, target_table, mature_labels, select_weights
from cross_index import (SOURCES, MODES, TIERS, ZILLOW_FILE, PAIR_KEYS, zillow_panel,
    roster, intersect, restrict, evaluate_transfer, mask_labels, values_for_rules, realized_agreement, constant)
from local_models import load_inputs, center_features, training_table, fit_three, score_frame, local_metrics
from diagnostics import block_interval, window_rows, paired_candidates
from spatial_validation import selection_dispersion

GROUP=['tier','mode','sample','predictor_source','outcome_source','evaluation','method']
SCORE_GROUP=['tier','mode','sample','source','method']
BLOCKS=(5,7,10)
TOL=1e-10


def prior_paths(cross_run):
    """Read only the input arguments. Never execute a recorded command."""
    meta=json.loads((cross_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require(meta.get('experiment')=='E04.1-4','Expected E04.1–4 metadata')
    cmd=meta.get('command')
    require(isinstance(cmd,list) and cmd and all(isinstance(s,str) for s in cmd),
            'Missing command. Supply all three E02 directories explicitly.')
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    for name in ('panel-run','benchmark-run','history-run'):
        parser.add_argument('--'+name,required=True,type=Path,action='append')
    args=parser.parse_args(cmd[1:])
    paths=(args.panel_run,args.benchmark_run,args.history_run)
    require(all(len(p)==1 for p in paths),'Ambiguous E02 paths')
    return tuple(p[0].resolve() for p in paths)


def rates_from_fred(raw):
    dates=[c for c in raw if str(c).lower() in ('date','observation_date')]
    require(len(dates)==1 and 'MORTGAGE30US' in raw,'FRED schema')
    d=pd.DataFrame({'date':pd.to_datetime(raw[dates[0]],errors='raise'),
                    'rate':pd.to_numeric(raw.MORTGAGE30US,errors='coerce')})
    require(not d.date.duplicated().any(),'Duplicate FRED dates')
    d=d.loc[np.isfinite(d.rate)&d.rate.gt(0)&d.date.dt.year.le(2025)].copy()
    d['year']=d.date.dt.year
    a=d.groupby('year').rate.agg(['mean','count'])
    a=a.loc[a['count'].ge(50),'mean']
    prev=a.copy(); prev.index=prev.index+1
    return (a-prev).dropna()


def reconcile_metrics(new,old,key=None):
    if key is None:
        key=GROUP+['origin']
    require(set(new.columns)==set(old.columns),'Metric column mismatch')
    require(not new.duplicated(key).any() and not old.duplicated(key).any(),'Duplicate metric keys')
    chk=new.merge(old,on=key,how='outer',suffixes=('_new','_old'),indicator=True,validate='one_to_one')
    require(chk._merge.eq('both').all(),'Metric group mismatch')
    n=0
    for col in sorted((set(new)&set(old))-set(key)):
        a,b=chk[col+'_new'],chk[col+'_old']
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            require(np.allclose(a.to_numpy(float),b.to_numpy(float),atol=1e-9,rtol=1e-9,equal_nan=True),'Metric mismatch: '+col)
        else: require(a.fillna('<NA>').eq(b.fillna('<NA>')).all(),'Metric mismatch: '+col)
        n+=len(chk)
    return n


def gate_row(f,interval_lower,windows):
    """All scheduled forecasts count; incomplete cases cannot pass the screen."""
    f=f.sort_values('origin')
    u=f.loc[f.usable]
    n=len(f)
    w=[x for x in windows if x['usable_floor']]
    rg={name:u.loc[mask,'lift'] for name,mask in
        [('rise',u.rate_change_1y.gt(0)),('fall',u.rate_change_1y.lt(0))]}
    row=dict(origins=n,usable=len(u),first=int(f.origin.min()),last=int(f.origin.max()),
        mean_spearman=u.spearman.mean(),mean_lift=u.lift.mean(),
        positive_lift_pct=100*(f.usable&f.lift.gt(TOL)).sum()/n,
        defined_rank_pct=100*(f.usable&f.spearman.notna()).sum()/n,
        min_roster=int(f.roster.min()),latest_roster=int(f.roster.iloc[-1]),
        min_full_coverage=f.label_coverage_pct.min(),min_selected_coverage=f.selected_coverage_pct.min(),
        min_distinct_selected_coverage=f.selected_distinct_coverage_pct.min(),
        stress_resolved_origins=int(f.stress_resolved.sum()),mean_stress_lift=f.stress_lift.mean(),
        rank_gate=bool(u.spearman.mean()>=.20),lift_gate=bool(u.lift.mean()>=2),
        consistency_gate=bool((f.usable&f.lift.gt(TOL)).mean()>=.70),
        defined_gate=bool((f.usable&f.spearman.notna()).mean()>=.90),
        usable_gate=bool(f.usable.all()),
        full_coverage_gate=bool(f.label_coverage_pct.min()>=95),
        selected_coverage_gate=bool(f.selected_coverage_pct.min()>=95 and f.selected_distinct_coverage_pct.min()>=95),
        latest_coverage_gate=bool(f.origin.max()==2020 and f.roster.iloc[-1]>=132),
        stress_gate=bool(f.stress_resolved.all() and f.stress_lift.mean()>TOL and
                         not (f.lift.gt(TOL)&~f.stress_lift.gt(TOL)).any()),
        disjoint_gate=bool(windows[0]['usable_floor'] and all(x['loo_min']>TOL for x in w)),
        rate_gate=bool(all(len(x)>=2 and x.mean()>TOL for x in rg.values())),
        interval_gate=bool(np.isfinite(interval_lower) and interval_lower>TOL))
    keys=[k for k in row if k.endswith('_gate')]
    row['ranking_screen_pass']=all(row[k] for k in keys)
    row['failed_gates']=';'.join(k for k in keys if not row[k])
    return row


def self_test():
    d=pd.DataFrame({'observation_date':pd.date_range('2000-01-06',periods=52,freq='7D').tolist()+
                pd.date_range('2001-01-04',periods=52,freq='7D').tolist(),
                'MORTGAGE30US':[5.]*52+[6.]*52})
    require(np.isclose(rates_from_fred(d).loc[2001],1),'Exact-year FRED change')
    f=pd.DataFrame({'origin':np.arange(2001,2021),'usable':True,'spearman':.3,'lift':3.,
        'roster':140,'observed':140,'label_coverage_pct':100.,'selected_coverage_pct':100.,
        'selected_distinct_coverage_pct':100.,'stress_resolved':True,'stress_lift':3.,
        'rate_change_1y':np.tile([-1.,1.],10)})
    w=window_rows(f,'lift','lift')
    require(gate_row(f,1.,w)['ranking_screen_pass'],'Positive synthetic gate')
    f.loc[0,'stress_resolved']=False; f.loc[0,'stress_lift']=np.nan
    require(not gate_row(f,1.,w)['ranking_screen_pass'],'Unresolved stress cannot pass')
    require(not gate_row(f.iloc[-1:],np.nan,window_rows(f.iloc[-1:],'lift','lift'))['ranking_screen_pass'],'Thin fold cannot pass')
    print('Synthetic tests: exact annual rate change, gate thresholds, unresolved stress and thin-fold exclusion PASS')


def main(panel_run,benchmark_run,history_run,cross_run):
    fh,geo,_,_,_,h,hashes,expected=load_inputs(panel_run,benchmark_run,history_run)
    meta=json.loads((cross_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require(meta['experiment']=='E04.1-4' and meta['input_hashes']==hashes,'Wrong E04 run/vintage')
    fp=cross_run/'E04_fixed_scores_PRIVATE.csv'
    require(digest(fp)==meta['scores_sha256'],'E04 score ledger changed')
    expected[fp]=meta['scores_sha256']
    names={f'{tier}_{mode}_{sample}_{src}_roster_PRIVATE.csv'
           for tier in TIERS for mode in MODES for sample in ('native','common','common_timing') for src in SOURCES}
    require(set(meta['roster_hashes'])==names,'Incomplete E04 roster manifest')
    for name,sha in meta['roster_hashes'].items():
        p=cross_run/name; require(digest(p)==sha,'E04 roster changed'); expected[p]=sha
    stage=panel_run/'frozen'
    zm=list(stage.rglob(ZILLOW_FILE)); rm=list(stage.rglob('MORTGAGE30US.csv'))
    require(len(zm)==len(rm)==1,'Frozen Zillow or FRED file missing')
    z=zillow_panel(pd.read_csv(zm[0],dtype={'RegionName':str}),geo)
    require(len(z)==3851 and z.zip_code.nunique()==149,'Zillow panel dimensions')
    panels={'FHFA':fh,'Zillow':z}
    rate=rates_from_fred(pd.read_csv(rm[0]))
    # Compare the independently computed reference-year rate change with E02.
    for (mode,t),g in h.groupby(['mode','year']):
        r=g.mortgage_rate_change_1y.dropna().unique()
        require(len(r)<=1,'E02 rate disagreement')
        if len(r): require(np.isclose(rate.get(t-(mode=='lag1'),np.nan),r[0],atol=1e-9,rtol=1e-9),'E02 rate parity')
    native={(tier,mode,src):roster(panels[src],mode,tier) for tier in TIERS for mode in MODES for src in SOURCES}
    rosters={}
    for tier in TIERS:
        timing=intersect(*(native[(tier,m,s)] for m in MODES for s in SOURCES))
        for mode in MODES:
            common=intersect(*(native[(tier,mode,s)] for s in SOURCES))
            for src in SOURCES:
                r=native[(tier,mode,src)]
                for sample,rr in [('native',r),('common',restrict(r,common)),('common_timing',restrict(r,timing))]:
                    rosters[(tier,mode,sample,src)]=rr
                    saved=pd.read_csv(cross_run/f'{tier}_{mode}_{sample}_{src}_roster_PRIVATE.csv',
                                     dtype={'zip_code':str},float_precision='round_trip')
                    require(saved[KEYS+['feature_year']].astype(str).equals(rr[KEYS+['feature_year']].astype(str)),'Reconstructed roster keys')
    trains={k:target_table(panels[k[2]],r) for k,r in native.items()}
    labels={k:target_table(panels[k[3]],r) for k,r in rosters.items()}
    s=pd.read_csv(fp,dtype={'zip_code':str},float_precision='round_trip')
    require(len(s)==289064 and not s.duplicated(SCORE_GROUP+PAIR_KEYS).any(),'E04 score count/keys')
    rows=[]; count=0; agreements=[]; overlaps=[]
    for (tier,mode,sample,t),f in s.groupby(['tier','mode','sample','year']):
        common=sample!='native'
        both=None
        if common:
            a=[labels[(tier,mode,sample,o)] for o in SOURCES]
            observed=[y.loc[y.year.eq(t)] for y in a]
            both=intersect(*(y.loc[y.label_available] for y in observed))
            agreements.append(dict(tier=tier,mode=mode,sample=sample,**realized_agreement(*observed)))
            for method,g in f.groupby('method'):
                if g.source.nunique()!=2:
                    continue  # Shrinkage requires ten mature years for each predictor.
                x,y=[g.loc[g.source.eq(o)].set_index('zip_code').sort_index() for o in SOURCES]
                require(x.index.equals(y.index) and x.k.iloc[0]==y.k.iloc[0],'Unmatched score overlap')
                rho=np.nan if constant(x.score) or constant(y.score) else x.score.rank().corr(y.score.rank())
                overlaps.append(dict(tier=tier,mode=mode,sample=sample,origin=t,method=method,
                    score_spearman=rho,score_top_overlap_pct=100*np.minimum(x.selection_weight,y.selection_weight).sum()/x.k.iloc[0]))
        for (src,method),g in f.groupby(['source','method']):
            rr=rosters[(tier,mode,sample,src)]
            test=rr.loc[rr.year.eq(t)]
            require(set(test.zip_code)==set(g.zip_code) and len(test)==len(g),'Score keys')
            require(g.feature_year.eq(t-(mode=='lag1')).all(),'Reference year')
            tr=mature_labels(trains[(tier,mode,src)],t)
            # Independently regenerate deterministic rule values on identical sorted keys.
            expected_values=values_for_rules(test,tr,tier,t)[method]
            cmp=test[PAIR_KEYS].assign(expected=expected_values).merge(g[PAIR_KEYS+['score']],on=PAIR_KEYS,validate='one_to_one')
            require(np.allclose(cmp.expected,cmp.score,atol=1e-9,rtol=1e-9),'Fixed score mismatch')
            w,k,ties=select_weights(g.score)
            require(np.allclose(w,g.selection_weight,atol=1e-12,rtol=0) and g.k.eq(k).all() and g.boundary_tie_count.eq(ties).all(),'Selection mismatch')
            count+=1
            for outcome in SOURCES if common else (src,):
                y=labels[(tier,mode,sample,outcome)]; y=y.loc[y.year.eq(t)]
                stress=mature_labels(trains[(tier,mode,outcome)],t)
                for paired in (False,True) if common else (False,):
                    m=evaluate_transfer(g,mask_labels(y,both) if paired else y,stress,outcome,paired=paired)
                    rows.append(dict(tier=tier,mode=mode,sample=sample,**m))
    metrics=pd.DataFrame(rows)
    require(count==2105 and len(metrics)==5510,'Reconciliation counts')
    checks=reconcile_metrics(metrics,pd.read_csv(cross_run/'E04_metrics.csv',float_precision='round_trip'))
    agreement=pd.DataFrame(agreements)
    overlap=pd.DataFrame(overlaps)
    keys=['tier','mode','sample','origin']
    agreement_checks=reconcile_metrics(agreement,pd.read_csv(cross_run/'E04_realized_agreement.csv'),keys)
    overlap_checks=reconcile_metrics(overlap,pd.read_csv(cross_run/'E04_score_overlap.csv'),keys+['method'])
    metrics['rate_change_1y']=[rate.get(t-(mode=='lag1'),np.nan) for t,mode in zip(metrics.origin,metrics['mode'])]
    out=Path(tempfile.mkdtemp(prefix='E04_diagnostics_')).resolve()
    print('Private run directory:',out,flush=True)
    print('Reconciled fixed score groups:',count,'; evaluation groups:',len(metrics),'; metric field comparisons:',checks,flush=True)
    print('FRED rate parity: PASS',flush=True)
    print('Reconciled realized agreement and score overlap fields:',agreement_checks,overlap_checks,flush=True)

    # One score-dispersion calculation per predictor population; outcome directions reuse it.
    dispersion={}
    for key,f in s.groupby(SCORE_GROUP):
        for block in BLOCKS:
            dispersion[key+(block,)]=selection_dispersion(f,geo.zip_code.tolist(),block)
    gates=[]; windows=[]; intervals=[]; regimes=[]
    for key,f in metrics.groupby(GROUP):
        f=f.sort_values('origin')
        meta_key=dict(zip(GROUP,key))
        tier,mode,sample,src,outcome,evaluation,method=key
        ff=f.copy(); ff.loc[~ff.usable,'lift']=np.nan
        ws=window_rows(ff,'lift','lift')
        windows.extend(dict(**meta_key,**w) for w in ws)
        for block in BLOCKS:
            lo,hi=block_interval(ff.origin,ff.lift,block)
            avg,maxw=dispersion[(tier,mode,sample,src,method,block)]
            intervals.append(dict(**meta_key,block=block,lower90=lo,upper90=hi,
                                  mean_selection_frequency_width_pp=avg,max_selection_frequency_width_pp=maxw))
        lo5,_=block_interval(ff.origin,ff.lift,5)
        gates.append(dict(**meta_key,**gate_row(f,lo5,ws)))
        masks={'rising_rates':f.rate_change_1y.gt(0),'falling_rates':f.rate_change_1y.lt(0),
            'unchanged_rates':f.rate_change_1y.eq(0),'unknown_rates':f.rate_change_1y.isna(),
            'positive_market':f.market_growth.gt(0),'negative_market':f.market_growth.lt(0),'flat_market':f.market_growth.eq(0)}
        for name,mask in masks.items():
            a=f.loc[mask&f.usable]
            regimes.append(dict(**meta_key,regime=name,origins=len(a),mean_lift=a.lift.mean(),mean_spearman=a.spearman.mean()))
    gates=pd.DataFrame(gates); windows=pd.DataFrame(windows); intervals=pd.DataFrame(intervals); regimes=pd.DataFrame(regimes)

    # Matched thin fit controls only, same-source outcomes. Neither transfer fit nor tuning.
    fit_scores=[]; fit_attempts=[]
    for mode in MODES:
        for sample in ('common','common_timing'):
            rr={src:rosters[('A',mode,sample,src)] for src in SOURCES}
            train={src:training_table(native[('A',mode,src)],trains[('A',mode,src)]) for src in SOURCES}
            dates=sorted(set(rr['FHFA'].year)&set(rr['Zillow'].year))
            for t in dates:
                test={src:center_features(rr[src].loc[rr[src].year.eq(t)]) for src in SOURCES}
                tr={src:mature_labels(train[src],t) for src in SOURCES}
                viable=all(len(test[src])>=50 and tr[src].year.nunique()>=10 for src in SOURCES)
                fit_attempts.append(dict(mode=mode,sample=sample,origin=t,
                     FHFA_mature_years=tr['FHFA'].year.nunique(),Zillow_mature_years=tr['Zillow'].year.nunique(),
                     roster=len(test['FHFA']),both_fit_feasible=viable))
                if not viable: continue
                require(set(test['FHFA'].zip_code)==set(test['Zillow'].zip_code),'Fit paired keys')
                for src in SOURCES:
                    for method,(values,_,_,_) in fit_three(tr[src],test[src],t).items():
                        sf=score_frame(test[src],tr[src],method,values)
                        sf['mode']=mode; sf['sample']=sample; sf['tier']='A'
                        fit_scores.append(sf)
    attempts=pd.DataFrame(fit_attempts)
    fit_rows=[]; fit_pairs=[]
    if fit_scores:
        fs=pd.concat(fit_scores,ignore_index=True)
        path=out/'E04_fit_scores_PRIVATE.csv'; fs.to_csv(path,index=False); fit_hash=digest(path)
        for (mode,sample,src,t,method),f in fs.groupby(['mode','sample','source','year','method']):
            y=labels[('A',mode,sample,src)]; y=y.loc[y.year.eq(t)]
            row=local_metrics(f,y)
            fit_rows.append(dict(mode=mode,sample=sample,source=src,**row))
        fm=pd.DataFrame(fit_rows)
        for (mode,sample,src,method),f in fm.groupby(['mode','sample','source','method']):
            bases=metrics.loc[metrics.tier.eq('A')&metrics['mode'].eq(mode)&metrics['sample'].eq(sample)&
                       metrics.predictor_source.eq(src)&metrics.outcome_source.eq(src)&metrics.evaluation.eq('available')&
                       metrics.method.isin(RANK_RULES[:-1])]
            candidates=paired_candidates(f,bases,'lift',True)
            val,rule,p=candidates[0]
            fit_pairs.append(dict(mode=mode,sample=sample,source=src,method=method,origins=len(f),
                best_fixed_rule=rule,mean_lift=f.lift.mean(),mean_spearman=f.spearman.mean(),
                delta_lift=(p.lift_candidate-p.lift_benchmark).mean(),
                delta_rank=(p.spearman_candidate-p.spearman_benchmark).mean(),
                centered_MAE=f.centered_MAE.mean(),centered_RMSE=f.centered_RMSE.mean(),
                disposition='exploratory_only_insufficient_windows' if len(f)<4 else 'requires_full_screen'))
        require(digest(path)==fit_hash,'Frozen fit scores changed')
    else:
        fm=pd.DataFrame(); fit_hash=None
    fit_pairs=pd.DataFrame(fit_pairs)
    for name,f in [('reconciled_metrics',metrics),('gates',gates),('windows',windows),('intervals',intervals),
                   ('regimes',regimes),('fit_calendar',attempts),('fit_metrics',fm),('fit_paired',fit_pairs)]:
        f.to_csv(out/f'E04_{name}.csv',index=False)
    # Aggregate plots (no ZIP-level output).
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    sel=(metrics.tier.eq('momentum')&metrics['mode'].eq('main')&metrics['sample'].eq('common')&
         metrics.evaluation.eq('available')&metrics.method.eq('momentum_1y'))
    fig,ax=plt.subplots(figsize=(12,6))
    for (src,oc),f in metrics.loc[sel].groupby(['predictor_source','outcome_source']):
        f=f.sort_values('origin'); ax.plot(f.origin,f.lift,marker='o',label=f'{src} -> {oc}')
    ax.axhline(0,color='gray'); ax.set(xlabel='Origin',ylabel='Lift (pp)',title='E04 fixed momentum — paired source rosters')
    ax.legend(); fig.tight_layout(); fig.savefig(out/'E04_momentum_lift.png',dpi=150); plt.close(fig)
    a=agreement.loc[agreement.tier.eq('momentum')&agreement['mode'].eq('main')&agreement['sample'].eq('common')].sort_values('origin')
    fig,ax=plt.subplots(figsize=(12,5)); ax.plot(a.origin,a.realized_top_overlap_pct,marker='o')
    ax.set(xlabel='Origin',ylabel='Fractional top-fifth overlap (%)',ylim=(0,100),title='Realized FHFA vs Zillow appreciation overlap')
    fig.tight_layout(); fig.savefig(out/'E04_realized_overlap.png',dpi=150); plt.close(fig)

    require(all(digest(p)==sha for p,sha in expected.items()),'Prior artifact modified')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps(dict(experiment='E04.5',git_head=head,
        input_hashes=hashes,prior_cross_scores_sha256=meta['scores_sha256'],fit_scores_sha256=fit_hash,
        script_sha256=digest(Path(__file__)),seed=21,draws=10000,block_lengths=BLOCKS,
        python=sys.version,platform=platform.platform(),command=sys.argv),indent=2),encoding='utf-8')
    cols=['predictor_source','outcome_source','origins','mean_spearman','mean_lift','positive_lift_pct',
          'min_selected_coverage','stress_resolved_origins','ranking_screen_pass','failed_gates']
    def momentum(f,sample='common',mode='main'):
        return f.loc[f.tier.eq('momentum')&f['sample'].eq(sample)&f['mode'].eq(mode)&
                     f.evaluation.eq('available')&f.method.eq('momentum_1y')]
    print('\nMAIN COMMON — MOMENTUM GATES')
    print(momentum(gates)[cols].round(3).to_string(index=False))
    print('\nMAIN COMMON — MOMENTUM, BOTH OUTCOMES OBSERVED (FROZEN SELECTIONS)')
    print(gates.loc[gates.tier.eq('momentum')&gates['sample'].eq('common')&gates['mode'].eq('main')&
                    gates.evaluation.eq('both_observed')&gates.method.eq('momentum_1y'),cols].round(3).to_string(index=False))
    print('\nCOMMON — MOMENTUM PREDICTOR AGREEMENT')
    print(overlap.loc[overlap.tier.eq('momentum')&overlap.method.eq('momentum_1y')].groupby(['mode','sample']).agg(
        origins=('origin','size'),mean_rank=('score_spearman','mean'),
        mean_top_overlap_pct=('score_top_overlap_pct','mean')).round(3).to_string())
    print('\nMAIN NATIVE — MOMENTUM GATES')
    print(momentum(gates,'native')[cols].round(3).to_string(index=False))
    print('\nCOMMON TIMING — MOMENTUM GATES')
    print(pd.concat([momentum(gates,'common_timing',mode).assign(timing=mode) for mode in MODES])[['timing']+cols].round(3).to_string(index=False))
    print('\nMAIN COMMON — MOMENTUM DISJOINT OFFSETS')
    print(momentum(windows)[['predictor_source','outcome_source','offset','windows','mean','loo_min','loo_max','usable_floor']].round(3).to_string(index=False))
    print('\nMAIN COMMON — MOMENTUM RATE/MARKET REGIMES')
    print(momentum(regimes)[['predictor_source','outcome_source','regime','origins','mean_lift','mean_spearman']].round(3).to_string(index=False))
    print('\nMAIN COMMON — MOMENTUM BLOCK INTERVALS')
    print(momentum(intervals)[['predictor_source','outcome_source','block','lower90','upper90','mean_selection_frequency_width_pp','max_selection_frequency_width_pp']].round(3).to_string(index=False))
    print('\nALL FIXED VARIANTS — SCREEN COUNTS (AVAILABLE OUTCOMES)')
    print(gates.loc[gates.evaluation.eq('available')].groupby(['tier','mode','sample']).ranking_screen_pass.agg(['sum','count']).to_string())
    print('\nALL FIXED AVAILABLE SCREEN PASSES')
    passed=gates.loc[gates.evaluation.eq('available')&gates.ranking_screen_pass]
    print(passed[['tier','mode','sample','method']+cols[:-1]].round(3).to_string(index=False))
    print('\nMATCHED FIT CONTROLS — EXPLORATORY ONLY')
    print(fit_pairs.round(3).to_string(index=False) if len(fit_pairs) else 'No feasible fits')
    print('Fit feasible dates:',attempts.groupby(['mode','sample']).both_fit_feasible.sum().to_dict())
    print('Postflight: frozen inputs, scores, rosters and prior ledgers unchanged')
    print('Overall: PASS (execution only; retrospective)')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('panel-run','benchmark-run','history-run','cross-run'): ap.add_argument('--'+name,type=Path)
    a=ap.parse_args(); self_test()
    if not a.self_test:
        if not a.cross_run: ap.error('--cross-run required')
        paths=(a.panel_run,a.benchmark_run,a.history_run)
        if any(paths) and not all(paths): ap.error('Supply all three E02 directories or none')
        if not any(paths): paths=prior_paths(a.cross_run)
        main(*(p.resolve() for p in paths),a.cross_run.resolve())
