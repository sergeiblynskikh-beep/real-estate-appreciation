"""E03.1–3: paired raw-growth OLS, centered excess OLS and fixed ridge.
Private inputs and outputs. Retrospective research only.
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
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler
from panel import FEATURES_A, KEYS, build_panel, geography, require
from benchmarks import (RANK_RULES, digest, verify_stage, freeze_roster, target_table,
                        mature_labels, select_weights, constant, evaluate_group)
from diagnostics import paired_candidates

MODELS = ('raw_g_ols','local_ols','local_ridge')
ALPHA = .1
CENTERED = [f'center_{c}' for c in FEATURES_A]


def center_features(roster):
    """Center on the observable full roster, not the labeled subset."""
    r = roster.copy()
    require(not r.duplicated(KEYS).any(),'Duplicate roster')
    x = r[FEATURES_A]
    mean = r.groupby(['source','market','year'])[FEATURES_A].transform('mean')
    r[CENTERED] = (x-mean).to_numpy()
    require(np.isfinite(r[CENTERED]).all().all(),'Invalid centered input')
    require(np.allclose(r.groupby(['source','market','year'])[CENTERED].mean(),0,atol=1e-10),
            'Centering mismatch')
    return r


def fit_three(train, test, origin):
    require(train.year.nunique()>=10 and train.endpoint_year.lt(origin).all(),'Maturity violation')
    require(train.label_available.all() and test.year.eq(origin).all(),'Wrong population')
    w = 1/train.groupby('year').year.transform('size')
    w = w/w.sum()
    require(np.isclose(w.sum(),1) and np.allclose(w.groupby(train.year).sum(),1/train.year.nunique()),
            'Unequal year weights')
    raw=LinearRegression(fit_intercept=True).fit(train[FEATURES_A],train.g,sample_weight=w)
    local=LinearRegression(fit_intercept=False).fit(train[CENTERED],train.e,sample_weight=w)
    scaler=StandardScaler(with_mean=False).fit(train[CENTERED],sample_weight=w)
    ridge=Ridge(alpha=ALPHA,fit_intercept=False).fit(scaler.transform(train[CENTERED]),train.e,sample_weight=w)
    results={
        'raw_g_ols':(raw.predict(test[FEATURES_A]),raw.coef_,float(raw.intercept_),np.ones(7)),
        'local_ols':(local.predict(test[CENTERED]),local.coef_,0.,np.ones(7)),
        'local_ridge':(ridge.predict(scaler.transform(test[CENTERED])),ridge.coef_/scaler.scale_,0.,scaler.scale_)
    }
    require(all(np.isfinite(v[0]).all() and np.isfinite(v[1]).all() for v in results.values()),'Invalid fit')
    return results


def training_table(roster, targets):
    # Center before attaching any realized label.
    return center_features(roster).merge(targets[KEYS+['endpoint_year','label_available','g','e']],
                                        on=KEYS,validate='one_to_one')


def score_frame(test, train, method, values):
    w,k,ties=select_weights(values)
    f=test[KEYS+['feature_year']].copy()
    f['method']=method; f['kind']='ranking'; f['score']=values
    f['selection_weight']=w; f['k']=k; f['boundary_tie_count']=ties
    f['constant_scores']=constant(values)
    f['training_rows']=len(train); f['training_years']=train.year.nunique()
    f['latest_training_endpoint']=int(train.endpoint_year.max())
    f['training_q10'],f['training_q90']=np.quantile(train.g,[.1,.9])
    return f


def local_metrics(scores, labels):
    m=evaluate_group(scores,labels)
    z=scores.merge(labels[KEYS+['e','label_available']],on=KEYS,validate='one_to_one')
    require(len(z)==len(scores),'Local error join mismatch')
    pred=z.score.to_numpy(float)
    actual=z.e.to_numpy(float); obs=np.isfinite(actual)
    d=(pred-pred.mean())[obs]-actual[obs]
    d_obs=pred[obs]-pred[obs].mean()-actual[obs] if obs.any() else np.array([])
    m.update(centered_MAE=float(np.mean(np.abs(d))) if len(d) else np.nan,
             centered_RMSE=float(np.sqrt(np.mean(d*d))) if len(d) else np.nan,
             observed_centered_MAE=float(np.mean(np.abs(d_obs))) if len(d_obs) else np.nan,
             observed_centered_RMSE=float(np.sqrt(np.mean(d_obs*d_obs))) if len(d_obs) else np.nan)
    return m


def self_test():
    rng=np.random.default_rng(23)
    n=16*12
    r=pd.DataFrame(rng.normal(size=(n,7)),columns=FEATURES_A)
    r['source']='FHFA'; r['market']='test'; r['zip_code']=np.tile([str(55000+i) for i in range(12)],16)
    r['year']=np.repeat(np.arange(1999,2015),12); r['feature_year']=r.year
    rc=center_features(r)
    lab=r[KEYS].copy(); lab['endpoint_year']=lab.year+5; lab['label_available']=True
    lab['g']=rc[CENTERED[0]]*3+lab.year%4*5
    lab['e']=lab.g-lab.groupby('year').g.transform('mean')
    tr=training_table(r,lab)
    t=r.iloc[-12:].copy(); t['year']=2020; t['feature_year']=2020
    t=center_features(t)
    fit=fit_three(mature_labels(tr,2020),t,2020)
    require(np.allclose(fit['local_ols'][0],3*t[CENTERED[0]]),'Known local relation')
    shifted=lab.copy(); shifted['g']+=1000+shifted.year
    shifted['e']=shifted.g-shifted.groupby('year').g.transform('mean')
    require(np.allclose(lab.e,shifted.e),'Common label shift')
    a=fit_three(mature_labels(training_table(r,shifted),2020),t,2020)
    for method in MODELS[1:]:
        require(np.allclose(a[method][0],fit[method][0]),'Common shift changes local scores')
    future=lab.iloc[-12:].copy(); future['year']=2015; future['endpoint_year']=2020
    future['g']=1e9; future['e']=1e9
    fr=r.iloc[-12:].copy(); fr['year']=2015; fr['feature_year']=2015
    tr2=training_table(pd.concat([r,fr]),pd.concat([lab,future]))
    a=fit_three(mature_labels(tr2,2020),t,2020)
    for method in MODELS:
        require(all(np.allclose(x,y) for x,y in zip(a[method],fit[method])),'Future label affects earlier fit')
    y=t[KEYS].copy(); y['g']=3*t[CENTERED[0]]+20; y['e']=y.g-y.g.mean(); y['label_available']=True
    sf=score_frame(t,tr,'local_ols',fit['local_ols'][0])
    m=local_metrics(sf,y)
    sf2=sf.copy(); sf2['score']+=50
    m2=local_metrics(sf2,y)
    require(np.allclose([m[k] for k in ('lift','spearman','centered_MAE')],[m2[k] for k in ('lift','spearman','centered_MAE')]),'Score shift changes local metric')
    missing=lab.copy(); missing.loc[0,['g','e']]=np.nan; missing.loc[0,'label_available']=False
    mt=training_table(r,missing)
    pd.testing.assert_frame_equal(tr[CENTERED],mt[CENTERED])
    print('Synthetic tests: centering before label join, common outcome shift, future-label isolation, weighted fits and scaling, prediction shift PASS')


def load_inputs(panel_run, benchmark_run, history_run):
    pm=json.loads((panel_run/'run_metadata_PRIVATE.json').read_text(encoding='utf-8'))
    bm=json.loads((benchmark_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    hm=json.loads((history_run/'metadata_PRIVATE.json').read_text(encoding='utf-8'))
    require((pm['experiment'],bm['experiment'],hm['experiment'])==('E02.1','E02.4','E02.5'),'Wrong runs')
    hashes=pm['input_hashes']
    require(hashes==bm['input_hashes']==hm['input_hashes'],'Vintage mismatch')
    bp=benchmark_run/'E02_fixed_scores_PRIVATE.csv'
    hp=history_run/'E02_linear_scores_PRIVATE.csv'
    rp=panel_run/'FHFA_A_roster_PRIVATE.csv'
    expected={bp:bm['scores_sha256'],hp:hm['scores_sha256'],rp:pm['roster_sha256']}
    require(bm['scores_sha256']==hm['benchmark_scores_sha256'] and pm['roster_sha256']==bm['prior_roster_sha256'],'Run linkage mismatch')
    require(all(digest(p)==h for p,h in expected.items()),'Prior artifact hash mismatch')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    stage=panel_run/'frozen'
    geo=geography(pd.read_csv(stage/'2025_Gaz_zcta_national.zip',sep='|',compression='zip',dtype={'GEOID':str}))
    panel=build_panel(pd.read_csv(stage/'hpi_at_zip5.csv',dtype={'zip_code':str}),geo)
    require(len(geo)==155 and len(panel)==6340 and panel.roster_A.sum()==5556,'Panel dimensions')
    b=pd.read_csv(bp,dtype={'zip_code':str},float_precision='round_trip')
    h=pd.read_csv(hp,dtype={'zip_code':str},float_precision='round_trip')
    require(len(b)==142230 and len(h)==33608,'Prior score counts')
    require(not b.duplicated(['mode','sample','method']+KEYS).any() and
            not h.duplicated(['mode','sample','method']+KEYS).any(),'Duplicate prior score keys')
    native={mode:freeze_roster(panel,lag) for mode,lag in [('main',0),('lag1',1)]}
    common=native['main'][KEYS].merge(native['lag1'][KEYS],on=KEYS,validate='one_to_one')
    rs={(mode,'native'):r for mode,r in native.items()}
    rs.update({(mode,'common'):r.merge(common,on=KEYS,validate='one_to_one') for mode,r in native.items()})
    return panel,geo,native,rs,b,h,hashes,expected


def summarize(metrics):
    rows=[]
    for (mode,sample,method),f in metrics.groupby(['mode','sample','method']):
        rows.append(dict(mode=mode,sample=sample,method=method,origins=len(f),
                         mean_spearman=f.spearman.mean(),mean_lift=f.lift.mean(),
                         positive_lift_pct=100*f.lift.gt(1e-10).mean(),defined_rank_pct=100*f.spearman.notna().mean(),
                         mean_stress_lift=f.stress_lift.mean(),min_selected_coverage_pct=f.selected_coverage_pct.min(),
                         centered_MAE=f.centered_MAE.mean(),centered_RMSE=f.centered_RMSE.mean()))
    return pd.DataFrame(rows)


def main(panel_run,benchmark_run,history_run):
    panel,geo,native,rs,b,h,hashes,expected=load_inputs(panel_run,benchmark_run,history_run)
    out=Path(tempfile.mkdtemp(prefix='E03_local_')).resolve()
    print('Private run directory:',out,flush=True)
    roster_hashes={}
    for (mode,sample),r in rs.items():
        p=out/f'{mode}_{sample}_roster_PRIVATE.csv'
        center_features(r).to_csv(p,index=False); roster_hashes[p]=digest(p)
    trains={mode:training_table(r,target_table(panel,r)) for mode,r in native.items()}
    raw=h.loc[h.method.eq('A_full')]
    fixed=b.loc[b.method.isin(RANK_RULES)]
    base=raw[['mode','sample','year']].drop_duplicates()
    require(len(base)==101,'E02 schedule mismatch')
    scores=[]; coeffs=[]; parity=[]
    for mode,sample,t in base.sort_values(['mode','sample','year']).itertuples(index=False,name=None):
        test=center_features(rs[(mode,sample)].loc[rs[(mode,sample)].year.eq(t)])
        tr=mature_labels(trains[mode],t)
        old=raw.loc[raw['mode'].eq(mode)&raw['sample'].eq(sample)&raw.year.eq(t)]
        require(set(test.zip_code)==set(old.zip_code),'E02 raw test keys')
        require(old.training_rows.eq(len(tr)).all() and old.training_years.eq(tr.year.nunique()).all(),'E02 train counts')
        for name,g in fixed.loc[fixed['mode'].eq(mode)&fixed['sample'].eq(sample)&fixed.year.eq(t)].groupby('method'):
            require(set(test.zip_code)==set(g.zip_code),'E02 benchmark keys')
        fit=fit_three(tr,test,t)
        for method,(values,beta,intercept,scale) in fit.items():
            f=score_frame(test,tr,method,values)
            f['mode']=mode; f['sample']=sample
            if method=='raw_g_ols':
                a=f.merge(old[KEYS+['score','selection_weight']],on=KEYS,validate='one_to_one',suffixes=('_new','_old'))
                require(len(a)==len(f),'Control join')
                err=float(np.max(np.abs(a.score_new-a.score_old)))
                require(np.allclose(a.score_new,a.score_old,rtol=1e-8,atol=1e-7),'Raw OLS score parity')
                require(np.allclose(a.selection_weight_new,a.selection_weight_old,atol=1e-12,rtol=0),'Raw selection parity')
                parity.append({'mode':mode,'sample':sample,'origin':t,'max_abs_error':err})
            scores.append(f)
            xx=tr[FEATURES_A if method=='raw_g_ols' else CENTERED].to_numpy(float)
            for feature,c,s in zip(FEATURES_A,beta,scale):
                coeffs.append(dict(mode=mode,sample=sample,origin=t,method=method,feature=feature,
                                   coefficient=c,scale=s,intercept=intercept,
                                   design_rank=int(np.linalg.matrix_rank(xx)),condition=float(np.linalg.cond(xx))))
    s=pd.concat(scores,ignore_index=True)
    require(not s.duplicated(['mode','sample','method']+KEYS).any(),'Duplicate E03 score keys')
    path=out/'E03_scores_PRIVATE.csv'; s.to_csv(path,index=False); sh=digest(path)
    print('E02 raw control parity:',len(parity),'groups; max absolute score difference:',max(x['max_abs_error'] for x in parity))
    print('Frozen E03 model scores:',len(s),'rows; groups:',len(parity)*3,flush=True)
    # Join only after every model score/selection has been frozen.
    targets={k:target_table(panel,r) for k,r in rs.items()}
    metrics=[]
    for (mode,sample,t,method),f in pd.concat([s,fixed],ignore_index=True).groupby(['mode','sample','year','method']):
        y=targets[(mode,sample)]
        m=local_metrics(f,y.loc[y.year.eq(t)])
        m.update(mode=mode,sample=sample)
        rate=raw.loc[raw['mode'].eq(mode)&raw['sample'].eq(sample)&raw.year.eq(t),'mortgage_rate_change_1y']
        require(rate.dropna().nunique()<=1,'Rate mismatch')
        m['rate_change_1y']=rate.mean()
        metrics.append(m)
    m=pd.DataFrame(metrics)
    require(len(m)==101*9,'Unexpected group count')
    # Local error of fixed rules is descriptive: their scores are not calibrated forecasts.
    summary=summarize(m)
    pairs=[]
    for (mode,sample),g in m.groupby(['mode','sample']):
        for method in MODELS:
            f=g.loc[g.method.eq(method)]
            for val,base_rule,z in paired_candidates(f,g.loc[g.method.isin(RANK_RULES)],'lift',True):
                pairs.append(dict(mode=mode,sample=sample,method=method,benchmark=base_rule,origins=len(z),
                    delta_lift=(z.lift_candidate-z.lift_benchmark).mean(),
                    delta_spearman=(z.spearman_candidate-z.spearman_benchmark).mean(),
                    delta_centered_MAE=(z.centered_MAE_candidate-z.centered_MAE_benchmark).mean(),
                    delta_centered_RMSE=(z.centered_RMSE_candidate-z.centered_RMSE_benchmark).mean()))
    pairs=pd.DataFrame(pairs)
    for name,f in [('metrics',m),('summary',summary),('paired',pairs),('coefficients',pd.DataFrame(coeffs)),('control_parity',pd.DataFrame(parity))]:
        f.to_csv(out/f'E03_{name}.csv',index=False)
    require(digest(path)==sh and all(digest(p)==v for p,v in roster_hashes.items()),'Frozen scores/rosters changed')
    require(all(digest(p)==v for p,v in expected.items()),'Prior artifact changed')
    verify_stage(panel_run,hashes); verify_stage(history_run,hashes)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    (out/'metadata_PRIVATE.json').write_text(json.dumps(dict(experiment='E03.1-3',git_head=head,
        input_hashes=hashes,prior_hashes={str(p):v for p,v in expected.items()},scores_sha256=sh,
        script_sha256=digest(Path(__file__)),python=sys.version,platform=platform.platform(),
        alpha=ALPHA,command=sys.argv),indent=2),encoding='utf-8')
    print('\nMAIN NATIVE — LOCAL RANKING AND ERROR')
    print(summary.loc[summary['mode'].eq('main')&summary['sample'].eq('native')].round(3).to_string(index=False))
    print('\nMAIN NATIVE — MODEL DELTAS VS MOMENTUM1')
    print(pairs.loc[pairs['mode'].eq('main')&pairs['sample'].eq('native')&pairs.benchmark.eq('momentum_1y')].round(3).to_string(index=False))
    print('\nCOMMON ROSTER — TIMING SENSITIVITY')
    print(summary.loc[summary['sample'].eq('common')&summary.method.isin(MODELS+('momentum_1y',))].round(3).to_string(index=False))
    print('\nPRIMARY DISJOINT LIFT')
    z=m.loc[m['mode'].eq('main')&m['sample'].eq('native')&m.origin.isin(range(1995,2021,5))&m.method.isin(MODELS+('momentum_1y',))]
    print(z.pivot(index='origin',columns='method',values='lift').round(3).to_string())
    print('Postflight: frozen inputs and previous ledgers unchanged')
    print('Overall: PASS (execution only)')
    print('Private run directory:',out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--self-test',action='store_true')
    for name in ('panel-run','benchmark-run','history-run'): ap.add_argument('--'+name,type=Path)
    a=ap.parse_args()
    self_test()
    if not a.self_test:
        if not all([a.panel_run,a.benchmark_run,a.history_run]): ap.error('All three run paths required')
        main(a.panel_run.resolve(),a.benchmark_run.resolve(),a.history_run.resolve())
