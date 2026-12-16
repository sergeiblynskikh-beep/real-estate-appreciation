"""E02.5: fixed weighted linear A, training-history controls; retrospective only.
Run --self-test first. Requires successful E02.1 and E02.4 private runs and
the reviewed local E01 replay helper. No new data or hyperparameter tuning.
"""
import argparse
from contextlib import redirect_stdout, redirect_stderr
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from panel import FEATURES_A, KEYS, build_panel, geography, require
from benchmarks import (digest, verify_stage, freeze_roster, target_table,
                        mature_labels, select_weights, constant, evaluate_group,
                        aggregate)

PANEL_CELLS = [3,11,15,17,20,22,24,31,34,38,40,42,46,48,53,55,63,65,
               72,73,75,78,81,86,91,98,100,102,103,105,108,110]
ARMS = ('C_rows','A_C_years','A_latest10','A_full')


def training_arms(mature):
    c=mature.loc[mature.C_complete]
    years=sorted(mature.year.unique())
    return {'C_rows':c,'A_C_years':mature.loc[mature.year.isin(c.year.unique())],
            'A_latest10':mature.loc[mature.year.isin(years[-10:])],
            'A_full':mature}


def fit_predict(train, test, t):
    require(train.year.nunique()>=10,'Too few mature years')
    require(train.endpoint_year.lt(t).all(),'Training maturity violation')
    require(train.label_available.all() and np.isfinite(train.g).all(),'Invalid training label')
    require(test.year.eq(t).all(),'Test origin mismatch')
    require(np.isfinite(train[FEATURES_A]).all().all() and np.isfinite(test[FEATURES_A]).all().all(),
            'Nonfinite features')
    weights=1/train.groupby('year').year.transform('size')
    require(np.allclose(weights.groupby(train.year).sum(),1),'Year weights not equal')
    model=LinearRegression(fit_intercept=True)
    model.fit(train[FEATURES_A],train.g,sample_weight=weights)
    result=model.predict(test[FEATURES_A])
    require(np.isfinite(result).all(),'Nonfinite predictions')
    return result


def self_test():
    rng=np.random.default_rng(21)
    n=60
    f=pd.DataFrame(rng.normal(size=(n,7)),columns=FEATURES_A)
    f['year']=np.repeat(np.arange(2000,2015),4)
    f['endpoint_year']=f.year+5
    f['g']=3+2*f[FEATURES_A[0]]
    f['label_available']=True
    f['C_complete']=(f.year>=2005)&(np.arange(n)%4<2)
    arms=training_arms(f)
    require(len(arms['C_rows'])==20 and len(arms['A_C_years'])==40 and
            len(arms['A_latest10'])==40 and len(arms['A_full'])==60,'Arm counts')
    test=f.iloc[:4].copy(); test['year']=2020
    for train in arms.values():
        require(np.allclose(fit_predict(train,test,2020),test.g),'Linear fit/weight test')
    future=f.iloc[:1].copy(); future['year']=2015; future['endpoint_year']=2020; future['g']=1e9
    extra=pd.concat([f,future],ignore_index=True)
    pd.testing.assert_frame_equal(mature_labels(extra,2020).reset_index(drop=True),f.reset_index(drop=True))
    try: fit_predict(extra,test,2020)
    except RuntimeError: pass
    else: raise RuntimeError('Immature label accepted')
    print('Synthetic tests: nested arms, equal-year weights, known linear fit, maturity and future-label isolation PASS')


def original_flags(root,runner,out):
    spec=importlib.util.spec_from_file_location('e01_reviewed_runner',runner)
    replay=importlib.util.module_from_spec(spec); spec.loader.exec_module(replay)
    stage=out/'frozen'; stage.mkdir()
    cells,notebook,nbhash=replay.read_reviewed_notebook(root,None)
    originals,copies,manifests=replay.prepare(root,stage)
    hashes={p.name:r['sha256'] for p,r in originals}
    print('Original/staged preflight: 35/35, notebook source 123/123',flush=True)
    os.environ['MPLBACKEND']='Agg'
    os.environ['MPLCONFIGDIR']=str(out/'mpl_config')
    sys.addaudithook(replay.block_network)
    cwd=Path.cwd()
    ns={'__name__':'__main__','display':lambda *a,**k:None}
    try:
        os.chdir(stage)
        with (out/'panel_reconstruction_PRIVATE.log').open('w',encoding='utf-8') as log, redirect_stdout(log),redirect_stderr(log):
            for i in PANEL_CELLS:
                print('Cell',i,flush=True)
                exec(compile(replay.replay_source(i,cells[i]),f'original_cell_{i}','exec'),ns)
        p=ns['df_fhfa_final']; conf=ns['feature_configurations']
        require(p.shape==(6340,53),'Original panel shape')
        require([len(conf[k]) for k in ['A - Baseline','B - Macro','C - Extended']]==[7,12,26],'Original feature counts')
        flags=p[['zip_code','year','mortgage_rate_change_1y']].copy()
        flags['A_original']=np.isfinite(p[conf['A - Baseline']]).all(axis=1)
        flags['C_complete']=np.isfinite(p[conf['C - Extended']]).all(axis=1)
        require(not flags.duplicated(['zip_code','year']).any(),'Duplicate flag key')
        require((~flags.C_complete|flags.A_original).all(),'C outside A')
        return flags,hashes,stage
    finally:
        os.chdir(cwd)
        for p,r in originals+copies: replay.verify(p,r)
        for p,q,h in manifests: require(replay.digest(p)==replay.digest(q)==h,'Manifest changed')
        require(replay.digest(notebook)==nbhash,'Notebook changed')
        print('Original panel reconstruction postflight: 35/35 each; notebook/manifests unchanged')


def main(root,runner,panel_run,benchmark_run):
    out=Path(tempfile.mkdtemp(prefix='E02_history_')).resolve()
    print('Private run directory:',out,flush=True)
    meta=json.loads((panel_run/'run_metadata_PRIVATE.json').read_text(encoding='utf-8'))
    bm=json.loads((benchmark_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require(meta['experiment']=='E02.1' and bm['experiment']=='E02.4','Wrong prior run')
    require(meta['input_hashes']==bm['input_hashes'],'Different source vintages')
    require(meta['roster_sha256']==bm['prior_roster_sha256'],'Different prior rosters')
    bm_scores=benchmark_run/'E02_fixed_scores_PRIVATE.csv'
    require(digest(bm_scores)==bm['scores_sha256'],'Benchmark scores changed')
    verify_stage(panel_run,meta['input_hashes'])
    flags,hashes,stage=original_flags(root,runner,out)
    require(hashes==meta['input_hashes'],'Original vintage differs from prior run')
    geo=geography(pd.read_csv(stage/'2025_Gaz_zcta_national.zip',sep='|',compression='zip',dtype={'GEOID':str}))
    raw=pd.read_csv(stage/'hpi_at_zip5.csv',dtype={'zip_code':str})
    p=build_panel(raw,geo)
    require(len(p)==6340 and p.roster_A.sum()==5556 and len(geo)==155,'Panel dimensions')
    check=p.merge(flags,on=['zip_code','year'],how='outer',validate='one_to_one',indicator=True)
    require(check._merge.eq('both').all() and check.roster_A.eq(check.A_original).all(),'Original vs rebuilt A eligibility mismatch')
    print('Original A eligibility reconciled: 6340/6340; C flags recovered')
    rosters={mode:freeze_roster(p,lag) for mode,lag in [('main',0),('lag1',1)]}
    for mode,r in rosters.items():
        flag=flags.rename(columns={'year':'feature_year'})
        rosters[mode]=r.merge(flag[['zip_code','feature_year','C_complete','mortgage_rate_change_1y']],
                              on=['zip_code','feature_year'],how='left',validate='many_to_one')
        require(rosters[mode].C_complete.notna().all(),'Missing C flag')
    common=rosters['main'][KEYS].merge(rosters['lag1'][KEYS],on=KEYS,validate='one_to_one')
    rs={(mode,'native'):r for mode,r in rosters.items()}
    for mode,r in rosters.items():
        rs[(mode,'common')]=r.merge(common,on=KEYS,validate='one_to_one')
    prior=pd.read_csv(bm_scores,dtype={'zip_code':str})
    prior=prior.loc[prior.method.eq('momentum_1y')]
    # Exact roster verification on every scheduled benchmark evaluation.
    for (mode,sample,t),old in prior.groupby(['mode','sample','year']):
        now=rs[(mode,sample)].loc[rs[(mode,sample)].year.eq(t)]
        require(set(old.zip_code)==set(now.zip_code),'Prior benchmark roster mismatch')
    allowed=set(map(tuple,prior[['mode','sample','year']].drop_duplicates().to_numpy()))
    rh={}
    for (mode,sample),r in rs.items():
        path=out/f'{mode}_{sample}_roster_PRIVATE.csv'; r.to_csv(path,index=False); rh[path]=digest(path)
    native_targets={mode:target_table(p,r) for mode,r in rosters.items()}
    schedules=[]; predictions=[]
    for (mode,sample),r in rs.items():
        train_all=rosters[mode].merge(native_targets[mode][KEYS+['endpoint_year','label_available','g','M','e']],
                                      on=KEYS,validate='one_to_one')
        for t in range(1995,2021):
            test=r.loc[r.year.eq(t)]
            mature=mature_labels(train_all,t)
            arms=training_arms(mature)
            for arm,train in arms.items():
                viable=(mode,sample,t) in allowed and len(test)>=50 and train.year.nunique()>=10
                schedules.append({'mode':mode,'sample':sample,'origin':t,'method':arm,'roster':len(test),
                                  'training_years':train.year.nunique(),'training_rows':len(train),
                                  'viable':viable})
                if not viable: continue
                values=fit_predict(train,test,t)
                w,k,ties=select_weights(values)
                f=test[KEYS+['feature_year','mortgage_rate_change_1y']].copy()
                f['method']=arm; f['kind']='absolute'; f['score']=values; f['selection_weight']=w
                f['k']=k; f['boundary_tie_count']=ties; f['constant_scores']=constant(values)
                f['training_rows']=len(train); f['training_years']=train.year.nunique()
                f['latest_training_endpoint']=int(train.endpoint_year.max())
                # Fixed full mature population stress quantiles for fair paired comparisons.
                f['training_q10'],f['training_q90']=np.quantile(mature.g,[.1,.9])
                f['mode']=mode; f['sample']=sample
                predictions.append(f)
    sched=pd.DataFrame(schedules)
    s=pd.concat(predictions,ignore_index=True)
    require(not s.duplicated(['mode','sample','method']+KEYS).any(),'Duplicate score key')
    require(s.latest_training_endpoint.lt(s.year).all(),'Maturity mismatch')
    for (mode,sample,t),f in s.groupby(['mode','sample','year']):
        old=prior.loc[prior['mode'].eq(mode)&prior['sample'].eq(sample)&prior.year.eq(t)]
        for arm,g in f.groupby('method'):
            require(set(g.zip_code)==set(old.zip_code),'Arm test keys differ')
    path=out/'E02_linear_scores_PRIVATE.csv'; s.to_csv(path,index=False); score_hash=digest(path)
    sched.to_csv(out/'E02_history_calendar.csv',index=False)
    print('Model scores frozen before evaluation:',len(s),'rows',flush=True)
    targets={key:target_table(p,r) for key,r in rs.items()}
    results=[]
    for (mode,sample,t,method),f in s.groupby(['mode','sample','year','method']):
        y=targets[(mode,sample)]; y=y.loc[y.year.eq(t)]
        m=evaluate_group(f,y)
        require(f.mortgage_rate_change_1y.dropna().nunique()<=1,'Rate is not common across ZIPs')
        m.update(mode=mode,sample=sample,rate_change_1y=f.mortgage_rate_change_1y.mean())
        results.append(m)
    metrics=pd.DataFrame(results)
    summary=aggregate(metrics)
    metrics.to_csv(out/'E02_linear_by_origin.csv',index=False)
    summary.to_csv(out/'E02_linear_summary.csv',index=False)
    mainm=metrics.loc[metrics['mode'].eq('main')&metrics['sample'].eq('native')]
    count=sched.loc[sched['mode'].eq('main')&sched['sample'].eq('native')&sched.origin.eq(2020)]
    require(int(count.loc[count.method.eq('A_full'),'training_rows'].iloc[0])==3986,'2020 full count mismatch')
    require(int(count.loc[count.method.eq('C_rows'),'training_rows'].iloc[0])==1922,'2020 C count mismatch')
    pairs=[]
    for (mode,sample),g in metrics.groupby(['mode','sample']):
        for a,b in [('C_rows','A_C_years'),('A_C_years','A_full'),('A_latest10','A_full')]:
            x=g.loc[g.method.eq(a)].merge(g.loc[g.method.eq(b)],on='origin',suffixes=('_old','_new'),validate='one_to_one')
            for schedule,z in [('all',x),('offset_0',x.loc[(x.origin-1995)%5==0])]:
                if z.empty: continue
                pairs.append({'mode':mode,'sample':sample,'old':a,'new':b,'schedule':schedule,'origins':len(z),
                              'first':z.origin.min(),'last':z.origin.max(),
                              'delta_lift':(z.lift_new-z.lift_old).mean(),
                              'delta_spearman':(z.spearman_new-z.spearman_old).mean(),
                              'delta_MAE':(z.MAE_new-z.MAE_old).mean(),
                              'delta_RMSE':(z.RMSE_new-z.RMSE_old).mean()})
    paired=pd.DataFrame(pairs); paired.to_csv(out/'E02_history_paired.csv',index=False)
    require(digest(path)==score_hash and all(digest(k)==v for k,v in rh.items()),'Frozen score/roster changed')
    require(digest(bm_scores)==bm['scores_sha256'],'Prior benchmark changed')
    verify_stage(panel_run,hashes); verify_stage(out,hashes)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps({'experiment':'E02.5','git_head':head,'script_sha256':digest(Path(__file__)),
                'input_hashes':hashes,'scores_sha256':score_hash,'benchmark_scores_sha256':bm['scores_sha256'],
                'python':sys.version,'command':sys.argv},indent=2),encoding='utf-8')
    print('\n2020 TRAINING ARM COUNTS')
    print(count[['method','training_years','training_rows','viable']].to_string(index=False))
    print('\nMAIN NATIVE — LINEAR A')
    q=summary.loc[summary['mode'].eq('main')&summary['sample'].eq('native')&summary.schedule.eq('all')]
    cols=['method','origins','mean_spearman','mean_lift','positive_lift_pct','defined_rank_pct',
          'mean_stress_lift','min_selected_coverage_pct','mean_MAE','mean_RMSE']
    print(q[cols].round(3).to_string(index=False))
    print('\nMAIN NATIVE — PAIRED HISTORY EFFECTS (new minus old)')
    print(paired.loc[paired['mode'].eq('main')&paired['sample'].eq('native')].round(3).to_string(index=False))
    print('\nPRIMARY DISJOINT LIFT')
    print(mainm.loc[mainm.origin.isin(range(1995,2021,5))].pivot(index='origin',columns='method',values='lift').round(3).to_string())
    print('\nCOMMON ROSTER — LAG SENSITIVITY')
    print(summary.loc[summary['sample'].eq('common')&summary.schedule.eq('all'),['mode']+cols].round(3).to_string(index=False))
    print('Evaluation groups:',len(metrics))
    print('Postflight: staged 35/35, prior benchmark scores and frozen rosters/scores unchanged')
    print('Overall: PASS')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('root','runner','panel-run','benchmark-run'):
        ap.add_argument('--'+name,type=Path)
    args=ap.parse_args()
    self_test()
    if not args.self_test:
        if not all([args.root,args.runner,args.panel_run,args.benchmark_run]): ap.error('All four paths required')
        main(args.root.resolve(),args.runner.resolve(),args.panel_run.resolve(),args.benchmark_run.resolve())
