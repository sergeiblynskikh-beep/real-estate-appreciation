"""E03.4–5: spatial robustness, temporal gates and matured incumbent.
Use only private E02/E03 run directories. No tuning, no new candidates.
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
from panel import KEYS, require
from benchmarks import (RANK_RULES, digest, verify_stage, target_table, mature_labels,
                        select_weights, make_scores, constant)
from local_models import (MODELS, center_features, training_table, fit_three,
                          score_frame, local_metrics, load_inputs, summarize)
from diagnostics import block_interval, window_rows, paired_candidates

QUADRANTS=('NW','NE','SW','SE')
BLOCKS=(5,7,10)
SEED=21
DRAWS=10000
TOL=1e-10
RULES=tuple(x for x in RANK_RULES if x!='zero_excess')


def split_quadrants(geo):
    lat,lon=geo.latitude.median(),geo.longitude.median()
    q=geo[['zip_code']].copy()
    q['quadrant']=np.char.add(np.where(geo.latitude>=lat,'N','S'),np.where(geo.longitude>=lon,'E','W'))
    require(not q.zip_code.duplicated().any(),'Duplicate geography')
    return q, float(lat), float(lon)


def reselection(scores, keys, method=None):
    s=scores.merge(keys[KEYS],on=KEYS,how='inner',validate='one_to_one')
    require(len(s)==len(keys),'Subset scores missing')
    w,k,ties=select_weights(s.score)
    s['selection_weight']=w; s['k']=k
    s['boundary_tie_count']=ties; s['constant_scores']=constant(s.score)
    if method is not None: s['method']=method
    return s


def selection_dispersion(scores,universe,block):
    """Block resampling of complete selection vectors. Absent ZIP contributes zero.
    Report dispersion in selection frequency across resamples, in percentage points.
    """
    t=sorted(scores.year.unique())
    if len(t)<2*block or not np.all(np.diff(t)==1): return np.nan,np.nan
    a=scores.pivot(index='year',columns='zip_code',values='selection_weight')
    a=a.reindex(index=t,columns=universe).fillna(0).to_numpy(float)
    rng=np.random.default_rng(SEED)
    starts=rng.integers(0,len(t)-block+1,size=(DRAWS,math.ceil(len(t)/block)))
    idx=(starts[:,:,None]+np.arange(block)).reshape(DRAWS,-1)[:,:len(t)]
    # Count resampled years, rather than allocating draws x years x ZIPs.
    counts=np.zeros((DRAWS,len(t)),float)
    np.add.at(counts,(np.repeat(np.arange(DRAWS),len(t)),idx.ravel()),1/len(t))
    draws=counts@a
    widths=100*(np.quantile(draws,.95,axis=0)-np.quantile(draws,.05,axis=0))
    return float(widths.mean()),float(widths.max())


def matured_incumbent(full_scores,metrics):
    """At T, choose the highest mean lift among fixed rules on earlier matured
    evaluation origins s+5<T. With none, use prespecified momentum_1y.
    No model selection/tuning. Reuse already frozen scores for the chosen rule.
    """
    choices=[]; rows=[]
    for (mode,sample),f in metrics.groupby(['mode','sample']):
        fixed=f.loc[f.method.isin(RULES)]
        for t in sorted(fixed.origin.unique()):
            past=fixed.loc[fixed.origin+5<t]
            counts=past.groupby('method').origin.nunique()
            require(counts.empty or (len(counts)==len(RULES) and counts.nunique()==1),'Unequal inner dates')
            means=past.groupby('method').lift.mean().dropna()
            choice='momentum_1y' if means.empty else sorted(means.index,key=lambda n:(-means[n],n))[0]
            a=full_scores.loc[full_scores['mode'].eq(mode)&full_scores['sample'].eq(sample)&
                              full_scores.year.eq(t)&full_scores.method.eq(choice)].copy()
            require(len(a)>0,'No incumbent scores')
            a['method']='matured_incumbent'
            rows.append(a)
            choices.append(dict(mode=mode,sample=sample,origin=t,chosen_rule=choice,
                                mature_inner_origins=int(past.origin.nunique()),
                                latest_inner_endpoint=int(past.origin.max()+5) if len(past) else np.nan))
    return pd.concat(rows,ignore_index=True),pd.DataFrame(choices)


def temporal_gates(metrics,scores,universe):
    gates=[]; windows=[]; intervals=[]; regimes=[]; pairs=[]
    for (mode,sample),pop in metrics.groupby(['mode','sample']):
        fixed=pop.loc[pop.method.isin(RULES)]
        for method,f in pop.groupby('method'):
            f=f.sort_values('origin'); n=len(f)
            w=window_rows(f,'lift','lift')
            windows.extend(dict(mode=mode,sample=sample,method=method,**x) for x in w)
            usable=[x for x in w if x['usable_floor']]
            window_gate=bool(w[0]['usable_floor'] and all(x['loo_min']>TOL for x in usable))
            score=scores.loc[scores['mode'].eq(mode)&scores['sample'].eq(sample)&scores.method.eq(method)]
            for block in BLOCKS:
                lo,hi=block_interval(f.origin,f.lift,block)
                avg_width,max_width=selection_dispersion(score,universe,block)
                intervals.append(dict(mode=mode,sample=sample,method=method,block=block,
                    origins=n,lower90=lo,upper90=hi,mean_selection_frequency_width_pp=avg_width,
                    max_selection_frequency_width_pp=max_width))
            groups={
                'rising_rates':f.rate_change_1y.gt(0),'falling_rates':f.rate_change_1y.lt(0),
                'unchanged_rates':f.rate_change_1y.eq(0),'unknown_rates':f.rate_change_1y.isna(),
                'positive_market':f.market_growth.gt(0),'negative_market':f.market_growth.lt(0),
                'flat_market':f.market_growth.eq(0)}
            rg={}
            for name,mask in groups.items():
                z=f.loc[mask]
                row=dict(mode=mode,sample=sample,method=method,regime=name,origins=len(z),
                         mean_lift=z.lift.mean(),mean_spearman=z.spearman.mean(),mean_stress_lift=z.stress_lift.mean())
                rg[name]=row; regimes.append(row)
            rate_gate=all(rg[k]['origins']>=2 and rg[k]['mean_lift']>TOL for k in ('rising_rates','falling_rates'))
            lo5,_=block_interval(f.origin,f.lift,5)
            lift=float(f.lift.mean()); rho=float(f.spearman.mean())
            row=dict(mode=mode,sample=sample,method=method,origins=n,mean_spearman=rho,
                mean_lift=lift,positive_lift_pct=100*f.lift.gt(TOL).mean(),defined_rank_pct=100*f.spearman.notna().mean(),
                mean_stress_lift=f.stress_lift.mean(),min_full_coverage=f.label_coverage_pct.min(),
                min_selected_coverage=f.selected_coverage_pct.min(),min_distinct_selected_coverage=f.selected_distinct_coverage_pct.min(),
                min_roster=int(f.roster.min()),latest_roster=int(f.roster.iloc[-1]),best_rank_rule='',
                extra_lift=np.nan,delta_rank=np.nan,rank_gate=bool(rho>=.20),lift_gate=bool(lift>=2),
                consistency_gate=bool(f.lift.gt(TOL).mean()>=.70),defined_gate=bool(f.spearman.notna().mean()>=.90),
                full_coverage_gate=bool(f.label_coverage_pct.min()>=95),
                selected_coverage_gate=bool(f.selected_coverage_pct.min()>=95 and f.selected_distinct_coverage_pct.min()>=95),
                latest_coverage_gate=bool(f.origin.max()==2020 and f.roster.iloc[-1]>=132),
                stress_gate=bool(f.stress_lift.mean()>TOL and not (f.lift.gt(TOL)&~f.stress_lift.gt(TOL)).any()),
                disjoint_gate=window_gate,rate_gate=rate_gate,interval_gate=bool(np.isfinite(lo5) and lo5>TOL),
                incremental_gate=method not in MODELS)
            if method in MODELS:
                candidates=paired_candidates(f,fixed,'lift',True)
                val,base,z=candidates[0]
                row.update(best_rank_rule=base,extra_lift=lift-val,delta_rank=rho-z.spearman_benchmark.mean(),
                           incremental_gate=bool(lift-val>=1 and rho>=z.spearman_benchmark.mean()))
                for val,base,z in paired_candidates(f,pop.loc[pop.method.isin(RANK_RULES+('matured_incumbent',))],'lift',True):
                    pairs.append(dict(mode=mode,sample=sample,method=method,benchmark=base,origins=len(z),
                        delta_lift=(z.lift_candidate-z.lift_benchmark).mean(),
                        delta_spearman=(z.spearman_candidate-z.spearman_benchmark).mean()))
            checks=[k for k in row if k.endswith('_gate')]
            row['ranking_screen_pass']=all(row[k] for k in checks)
            row['failed_gates']=';'.join(k for k in checks if not row[k])
            gates.append(row)
    return tuple(pd.DataFrame(a) for a in (gates,windows,intervals,regimes,pairs))


def self_test():
    g=pd.DataFrame({'zip_code':['55001','55002','55003','55004','55005'],
                    'latitude':[1,1,-1,-1,0],'longitude':[-1,1,-1,1,0]})
    q,lat,lon=split_quadrants(g)
    require(q.quadrant.tolist()==['NW','NE','SW','SE','NE'],'Quadrant boundaries')
    x=pd.DataFrame({'source':'FHFA','market':'test','year':2020,'zip_code':['55001','55002','55003','55004','55005'],
                    'score':[5.,4.,3.,2.,1.]})
    z=reselection(x,x.iloc[1:]); require(z.selection_weight.tolist()==[1,0,0,0],'Reselection')
    # A mature-only rule chooser must ignore outcomes with endpoint at or after T.
    records=[]; vals=[]
    for t in range(1995,2003):
        for method in RULES:
            records.append(dict(mode='main',sample='native',origin=t,method=method,
                                lift=(1 if method=='momentum_1y' else 0) if t<2001 else
                                     (100 if method=='momentum_5y' else 0)))
            vals.append(dict(mode='main',sample='native',year=t,method=method))
    _,choice=matured_incumbent(pd.DataFrame(vals),pd.DataFrame(records))
    require(choice.chosen_rule.eq('momentum_1y').all(),'Immature incumbent selection')
    ss=pd.DataFrame({'year':np.repeat(np.arange(1995,2005),2),'zip_code':np.tile(['55001','55002'],10),
                     'selection_weight':np.tile([1.,0.],10)})
    require(np.allclose(selection_dispersion(ss,['55001','55002'],5),[0,0],atol=1e-9),'Selection block test')
    # GroupBy.observed is a pandas boolean option, not the observed column.
    coverage=pd.DataFrame({'mode':['main','main'],'sample':['native','native'],
                           'quadrant':['NE','NE'],'design':['holdout','holdout'],
                           'origin':[2020,2020],'observed':[21,21]})
    counts=coverage.groupby(['mode','sample','quadrant','design','origin'])['observed'].agg(['min','max']).reset_index()
    require(len(counts)==1 and counts['min'].iloc[0]==21 and counts['max'].iloc[0]==21,
            'Observed coverage aggregation')
    print('Synthetic tests: fixed quadrant boundaries, subset reselection, mature-only incumbent, selection frequency blocks, observed coverage aggregation PASS')


def main(panel_run,benchmark_run,history_run,local_run):
    panel,geo,native,rs,b,h,hashes,expected=load_inputs(panel_run,benchmark_run,history_run)
    lm=json.loads((local_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    lp=local_run/'E03_scores_PRIVATE.csv'
    require(lm['experiment']=='E03.1-3' and lm['input_hashes']==hashes,'E03 run mismatch')
    require(digest(lp)==lm['scores_sha256'],'E03 score hash mismatch')
    expected[lp]=lm['scores_sha256']
    s=pd.read_csv(lp,dtype={'zip_code':str},float_precision='round_trip')
    require(len(s)==42669 and not s.duplicated(['mode','sample','method']+KEYS).any(),'E03 ledger keys/count')
    fixed=b.loc[b.method.isin(RANK_RULES)].copy()
    allscores=pd.concat([s,fixed],ignore_index=True)
    targets={key:target_table(panel,r) for key,r in rs.items()}
    rates=h.loc[h.method.eq('A_full')].groupby(['mode','sample','year']).mortgage_rate_change_1y.mean()
    results=[]
    for (mode,sample,t,method),f in allscores.groupby(['mode','sample','year','method']):
        at=rs[(mode,sample)]; at=at.loc[at.year.eq(t)]
        require(set(at.zip_code)==set(f.zip_code),'Main evaluation key mismatch')
        w,k,ties=select_weights(f.score)
        require(np.allclose(w,f.selection_weight,atol=1e-12,rtol=0) and f.k.eq(k).all() and f.boundary_tie_count.eq(ties).all(),'Selection mismatch')
        y=targets[(mode,sample)]
        m=local_metrics(f,y.loc[y.year.eq(t)])
        m.update(mode=mode,sample=sample,rate_change_1y=rates.loc[(mode,sample,t)])
        results.append(m)
    m=pd.DataFrame(results)
    require(len(m)==909,'E03 group count')
    old=pd.read_csv(local_run/'E03_metrics.csv',float_precision='round_trip')
    key=['mode','sample','origin','method']
    chk=m.merge(old,on=key,how='outer',suffixes=('_new','_old'),indicator=True,validate='one_to_one')
    require(chk._merge.eq('both').all(),'E03 metric keys')
    comparisons=0
    for col in sorted((set(m)&set(old))-set(key)):
        a,c=chk[col+'_new'],chk[col+'_old']
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(c):
            require(np.allclose(a.to_numpy(float),c.to_numpy(float),atol=1e-9,rtol=1e-9,equal_nan=True),'Metric mismatch '+col)
        else: require(a.fillna('<NA>').eq(c.fillna('<NA>')).all(),'Metric mismatch '+col)
        comparisons+=len(chk)
    out=Path(tempfile.mkdtemp(prefix='E03_robustness_')).resolve()
    print('Private run directory:',out,flush=True)
    inc,choices=matured_incumbent(allscores,m)
    ip=out/'E03_incumbent_scores_PRIVATE.csv'; inc.to_csv(ip,index=False); ih=digest(ip)
    incm=[]
    for (mode,sample,t),f in inc.groupby(['mode','sample','year']):
        y=targets[(mode,sample)]
        mm=local_metrics(f,y.loc[y.year.eq(t)])
        mm.update(mode=mode,sample=sample,rate_change_1y=rates.loc[(mode,sample,t)]); incm.append(mm)
    m=pd.concat([m,pd.DataFrame(incm)],ignore_index=True)
    allscores=pd.concat([allscores,inc],ignore_index=True)
    gates,windows,intervals,regimes,pairs=temporal_gates(m,allscores,geo.zip_code.tolist())
    print('Main ledger: 909 groups reconciled;',comparisons,'field comparisons; matured incumbent:',len(choices),'groups',flush=True)
    q,lat,lon=split_quadrants(geo)
    qmap=q.set_index('zip_code').quadrant
    print('Quadrant sizes:',q.quadrant.value_counts().sort_index().to_dict(),flush=True)
    # Freeze training/test geography and observable rosters before any holdout scores.
    rosters={}; roster_hashes={}; schedules=[]; sp=[]
    dates=s[['mode','sample','year']].drop_duplicates()
    for quadrant in QUADRANTS:
        for mode,r in native.items():
            kept=r.loc[r.zip_code.map(qmap).ne(quadrant)].copy()
            tr_path=out/f'{mode}_{quadrant}_retained_roster_PRIVATE.csv'
            center_features(kept).to_csv(tr_path,index=False); roster_hashes[tr_path]=digest(tr_path)
            train_all=training_table(kept,target_table(panel,kept))
            for sample in ('native','common'):
                r=rs[(mode,sample)]
                inside=r.loc[r.zip_code.map(qmap).eq(quadrant)].copy()
                outside=r.loc[r.zip_code.map(qmap).ne(quadrant)].copy()
                for design,rr in [('holdout',inside),('drop',outside)]:
                    rosters[(mode,sample,quadrant,design)]=rr
                    rp=out/f'{mode}_{sample}_{quadrant}_{design}_roster_PRIVATE.csv'
                    center_features(rr).to_csv(rp,index=False); roster_hashes[rp]=digest(rp)
                for t in sorted(dates.loc[dates['mode'].eq(mode)&dates['sample'].eq(sample),'year']):
                    tr=mature_labels(train_all,t)
                    for design,rr in [('holdout',inside),('drop',outside)]:
                        test=center_features(rr.loc[rr.year.eq(t)])
                        viable=len(test)>=20 and (design=='drop' or tr.year.nunique()>=10)
                        schedules.append(dict(mode=mode,sample=sample,quadrant=quadrant,design=design,origin=t,
                            roster=len(test),retained_mature_years=tr.year.nunique(),forecast_viable=viable))
                        if not viable: continue
                        prior=allscores.loc[allscores['mode'].eq(mode)&allscores['sample'].eq(sample)&allscores.year.eq(t)&
                                            allscores.method.isin(MODELS+RANK_RULES)]
                        frames=[]
                        if design=='holdout':
                            # Retained geography only: center inputs and construct mature excess
                            # after excluding the entire held-out quadrant.
                            require(set(tr.zip_code).isdisjoint(test.zip_code),'Held-out training leak')
                            for method,(values,beta,intercept,scale) in fit_three(tr,test,t).items():
                                frames.append(score_frame(test,tr,method,values))
                            bench=make_scores(test,tr,t)
                            frames.append(bench.loc[bench.method.isin(RANK_RULES)])
                            # Same subset, original full-history rule as an additional hurdle.
                            hist=prior.loc[prior.method.eq('historical_excess_shrunk')]
                            frames.append(reselection(hist,test,'historical_excess_full_history'))
                        else:
                            for method,f in prior.groupby('method'):
                                frames.append(reselection(f,test))
                        for f in frames:
                            f=f.copy(); f['mode']=mode; f['sample']=sample; f['quadrant']=quadrant; f['design']=design
                            sp.append(f)
    sp=pd.concat(sp,ignore_index=True)
    require(not sp.duplicated(['mode','sample','quadrant','design','method']+KEYS).any(),'Spatial score keys')
    spp=out/'E03_spatial_scores_PRIVATE.csv'; sp.to_csv(spp,index=False); sph=digest(spp)
    print('Spatial scores frozen:',len(sp),'rows; no outcome-based eligibility',flush=True)
    # Only now construct evaluation targets within each subset.
    st={key:target_table(panel,r) for key,r in rosters.items()}
    spatial=[]
    for (mode,sample,quadrant,design,t,method),f in sp.groupby(['mode','sample','quadrant','design','year','method']):
        y=st[(mode,sample,quadrant,design)]; y=y.loc[y.year.eq(t)]
        mm=local_metrics(f,y)
        mm.update(mode=mode,sample=sample,quadrant=quadrant,design=design,usable=mm['observed']>=20)
        spatial.append(mm)
    spatial=pd.DataFrame(spatial)
    schedule=pd.DataFrame(schedules)
    counts=spatial.groupby(['mode','sample','quadrant','design','origin'])['observed'].agg(['min','max']).reset_index()
    require(counts['min'].eq(counts['max']).all(),'Spatial observed counts differ by method')
    schedule=schedule.merge(counts.drop(columns='max').rename(columns={'min':'observed'}),
                            on=['mode','sample','quadrant','design','origin'],how='left',validate='one_to_one')
    schedule['usable']=schedule.forecast_viable&schedule.observed.ge(20)
    schedule['reason']=np.where(~schedule.forecast_viable,'roster_lt20_or_mature_years_lt10',
                        np.where(~schedule.usable,'observed_lt20',''))
    summaries=[]; spatial_pairs=[]
    for (mode,sample,quadrant,design),pop in spatial.groupby(['mode','sample','quadrant','design']):
        pop=pop.loc[pop.usable]
        for method,f in pop.groupby('method'):
            for offset,z in [('all',f)]+[(str(i),f.loc[(f.origin-1995)%5==i]) for i in range(5)]:
                if z.empty: continue
                summaries.append(dict(mode=mode,sample=sample,quadrant=quadrant,design=design,method=method,
                   schedule=offset,origins=len(z),mean_lift=z.lift.mean(),mean_spearman=z.spearman.mean(),
                   positive_lift_pct=100*z.lift.gt(TOL).mean(),min_selected_coverage=z.selected_coverage_pct.min(),
                   centered_MAE=z.centered_MAE.mean(),centered_RMSE=z.centered_RMSE.mean()))
            if method in MODELS:
                bases=pop.loc[pop.method.isin(RULES+('historical_excess_full_history',))]
                val,base,z=paired_candidates(f,bases,'lift',True)[0]
                spatial_pairs.append(dict(mode=mode,sample=sample,quadrant=quadrant,design=design,
                    method=method,origins=len(z),strongest_rule=base,delta_lift=(z.lift_candidate-z.lift_benchmark).mean(),
                    delta_spearman=(z.spearman_candidate-z.spearman_benchmark).mean()))
    ss=pd.DataFrame(summaries); ps=pd.DataFrame(spatial_pairs)
    for name,f in [('metrics_reconciled',m),('incumbent_choices',choices),('gates',gates),('windows',windows),
                   ('intervals',intervals),('regimes',regimes),('paired',pairs),('spatial_schedule',schedule),
                   ('spatial_metrics',spatial),('spatial_summary',ss),('spatial_paired',ps)]:
        f.to_csv(out/f'E03_{name}.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    main=m.loc[m['mode'].eq('main')&m['sample'].eq('native')]
    fig,ax=plt.subplots(figsize=(12,6))
    for method in MODELS+('momentum_1y','matured_incumbent'):
        f=main.loc[main.method.eq(method)].sort_values('origin')
        ax.plot(f.origin,f.lift,label=method,marker='o',markersize=3)
    ax.axhline(0,color='gray'); ax.set(xlabel='Origin',ylabel='Top-fifth lift (pp)',title='E03 local models and fixed/matured benchmarks')
    ax.legend(); fig.tight_layout(); fig.savefig(out/'E03_lift.png',dpi=150); plt.close(fig)
    coef=pd.read_csv(local_run/'E03_coefficients.csv')
    c=coef.loc[coef['mode'].eq('main')&coef['sample'].eq('native')]
    features=list(c.feature.unique())
    fig,axes=plt.subplots(len(features),1,figsize=(12,2.3*len(features)),sharex=True)
    for ax,feature in zip(axes,features):
        for method,f in c.loc[c.feature.eq(feature)].groupby('method'):
            f=f.sort_values('origin'); ax.plot(f.origin,f.coefficient,label=method)
        ax.axhline(0,color='gray',linewidth=.7); ax.set_ylabel(feature,fontsize=8)
    axes[0].legend(); axes[-1].set_xlabel('Origin'); fig.tight_layout()
    fig.savefig(out/'E03_coefficients.png',dpi=150); plt.close(fig)
    require(all(digest(p)==v for p,v in roster_hashes.items()) and digest(spp)==sph and digest(ip)==ih,'New frozen ledger changed')
    require(all(digest(p)==v for p,v in expected.items()),'Prior ledger changed')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps(dict(experiment='E03.4-5',git_head=head,
        input_hashes=hashes,prior_scores_sha256=lm['scores_sha256'],spatial_scores_sha256=sph,incumbent_scores_sha256=ih,
        script_sha256=digest(Path(__file__)),python=sys.version,platform=platform.platform(),
        seed=SEED,draws=DRAWS,block_lengths=BLOCKS,command=sys.argv),indent=2),encoding='utf-8')
    print('\nMAIN NATIVE — TEMPORAL GATES')
    cols=['method','origins','mean_spearman','mean_lift','extra_lift','min_selected_coverage','ranking_screen_pass','failed_gates']
    print(gates.loc[gates['mode'].eq('main')&gates['sample'].eq('native'),cols].round(3).to_string(index=False))
    print('\nMAIN NATIVE — BLOCK INTERVALS AND SELECTION FREQUENCY')
    cols=['method','block','lower90','upper90','mean_selection_frequency_width_pp','max_selection_frequency_width_pp']
    print(intervals.loc[intervals['mode'].eq('main')&intervals['sample'].eq('native')&intervals.method.isin(MODELS+('momentum_1y','matured_incumbent')),cols].round(3).to_string(index=False))
    print('\nMAIN NATIVE — SPATIAL COVERAGE')
    z=schedule.loc[schedule['mode'].eq('main')&schedule['sample'].eq('native')]
    print(z.groupby(['design','quadrant']).agg(attempts=('origin','size'),usable=('usable','sum'),min_roster=('roster','min'),min_observed=('observed','min')).to_string())
    print('\nMAIN NATIVE — SPATIAL LIFT, ALL USABLE ORIGINS')
    z=ss.loc[ss['mode'].eq('main')&ss['sample'].eq('native')&ss.schedule.eq('all')&ss.method.isin(MODELS+('momentum_1y',))]
    print(z.pivot(index=['design','quadrant'],columns='method',values='mean_lift').round(3).to_string())
    print('\nMAIN NATIVE — SPATIAL PAIRED STRONGEST RULE HURDLES')
    print(ps.loc[ps['mode'].eq('main')&ps['sample'].eq('native')].round(3).to_string(index=False))
    print('\nMAIN NATIVE — MATURED INCUMBENT RULE COUNTS')
    print(choices.loc[choices['mode'].eq('main')&choices['sample'].eq('native')].chosen_rule.value_counts().to_string())
    print('\nALL VARIANTS — RANKING SCREEN COUNTS')
    print(gates.groupby(['mode','sample']).ranking_screen_pass.sum().to_string())
    print('Spatial evaluation groups:',len(spatial),'usable:',int(spatial.usable.sum()))
    print('Postflight: all frozen inputs, rosters and ledgers unchanged')
    print('Overall: PASS (execution only; retrospective)')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('panel-run','benchmark-run','history-run','local-run'):
        ap.add_argument('--'+name,type=Path)
    a=ap.parse_args(); self_test()
    if not a.self_test:
        if not all([a.panel_run,a.benchmark_run,a.history_run,a.local_run]): ap.error('Four run paths required')
        main(a.panel_run.resolve(),a.benchmark_run.resolve(),a.history_run.resolve(),a.local_run.resolve())
