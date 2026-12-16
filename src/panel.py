"""E02.1: reconstruct the frozen FHFA panel, roster and feasibility calendar.
No model fit or performance evaluation. Private outputs outside the repository.
Usage: python src/panel.py --root . --runner <private-E01-runner>
       python src/panel.py --self-test
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
import tempfile
import numpy as np
import pandas as pd

FEATURES_A = ['past_growth_1y','past_growth_3y','past_growth_5y',
              'volatility_5y','positive_years_5y','distance_minneapolis','distance_st_paul']
KEYS = ['source','market','zip_code','year']
HORIZON = 5


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def geography(raw):
    raw = raw.copy()
    raw.columns = raw.columns.str.strip()
    geo = raw[['GEOID','INTPTLAT','INTPTLONG']].rename(columns={
        'GEOID':'zip_code','INTPTLAT':'latitude','INTPTLONG':'longitude'})
    geo['zip_code'] = geo.zip_code.astype('string').str.strip().str.zfill(5)
    require(geo.zip_code.str.fullmatch(r'\d{5}').fillna(False).all(), 'Invalid geography ZIP')
    require(not geo.zip_code.duplicated().any(), 'Duplicate geography ZIP')
    lat, lon = np.radians(geo.latitude), np.radians(geo.longitude)
    require(np.isfinite(geo[['latitude','longitude']].to_numpy()).all(), 'Nonfinite geography')
    for city, a, b in [('minneapolis',44.9778,-93.2650),('st_paul',44.9490,-93.0930)]:
        a,b = np.radians([a,b])
        h = np.sin((a-lat)/2)**2 + np.cos(lat)*np.cos(a)*np.sin((b-lon)/2)**2
        geo['distance_'+city] = 2*3958.76*np.arcsin(np.sqrt(np.clip(h,0,1)))
    geo['distance_min'] = geo[['distance_minneapolis','distance_st_paul']].min(axis=1)
    return geo.loc[geo.zip_code.str[:3].isin([str(x) for x in range(550,568)]) &
                   geo.distance_min.le(30)].sort_values('zip_code').reset_index(drop=True)


def build_panel(hpi, geo):
    """Only origin and prior reference-year observations enter predictors."""
    hpi=hpi[['zip_code','year','hpi']].copy()
    hpi['zip_code']=hpi.zip_code.astype('string').str.strip().str.zfill(5)
    require(hpi.zip_code.str.fullmatch(r'\d{5}').fillna(False).all(), 'Invalid housing ZIP')
    years=pd.to_numeric(hpi.year,errors='raise')
    require(np.isfinite(years).all() and (years==np.floor(years)).all(), 'Invalid year')
    hpi['year']=years.astype(int)
    hpi['hpi']=pd.to_numeric(hpi.hpi,errors='raise').astype(float)
    require(not hpi.duplicated(['zip_code','year']).any(), 'Duplicate housing ZIP/year')
    p=hpi.loc[np.isfinite(hpi.hpi)&hpi.hpi.gt(0)].merge(geo,on='zip_code',how='inner',validate='many_to_one')
    p=p.sort_values(['zip_code','year']).reset_index(drop=True)
    for lag in range(1,6):
        prev=p[['zip_code','year','hpi']].rename(columns={'hpi':f'value_lag_{lag}y'})
        prev['year']+=lag
        p=p.merge(prev,on=['zip_code','year'],how='left',validate='one_to_one')
    for lag in (1,3,5):
        p[f'past_growth_{lag}y']=100*(p.hpi/p[f'value_lag_{lag}y']-1)
    returns=pd.DataFrame({f'r{k}':100*(p['hpi' if k==0 else f'value_lag_{k}y']/p[f'value_lag_{k+1}y']-1) for k in range(5)})
    complete=np.isfinite(returns).all(axis=1)
    p['volatility_5y']=returns.std(axis=1,ddof=1).where(complete)
    p['positive_years_5y']=returns.gt(0).sum(axis=1).where(complete)
    p['source']='FHFA'; p['market']='Twin Cities 155-ZCTA universe'
    p['reference_year']=p.year
    p['reporting_cutoff']=(p.year+1).astype(str)+'-06-30'
    p['known_at']=pd.NA  # Actual historical release dates not established by frozen inputs.
    p['availability_status']='retrospective_unknown_release_vintage'
    p['roster_A']=np.isfinite(p[FEATURES_A]).all(axis=1)
    p['exclusion_reason']=np.where(p.roster_A,'','incomplete_A_history_or_geography')
    require(not p.duplicated(KEYS).any(), 'Duplicate panel keys')
    # Independent exact-year verification of all five lag values.
    lookup=p.set_index(['zip_code','year']).hpi
    for lag in range(1,6):
        expected=lookup.reindex(pd.MultiIndex.from_arrays([p.zip_code,p.year-lag])).to_numpy()
        require(np.allclose(expected,p[f'value_lag_{lag}y'].to_numpy(),equal_nan=True,rtol=1e-12,atol=1e-12), 'Lag mismatch')
    return p


def attach_labels(panel):
    """Separate mature target table; input roster already frozen; never changes it."""
    roster=panel.loc[panel.roster_A,KEYS+['hpi']].copy()
    roster['endpoint_year']=roster.year+HORIZON
    future=panel[KEYS+['hpi']].rename(columns={'year':'endpoint_year','hpi':'endpoint_value'})
    out=roster.merge(future,on=['source','market','zip_code','endpoint_year'],how='left',validate='one_to_one')
    out['label_available']=np.isfinite(out.endpoint_value)&out.endpoint_value.gt(0)
    out['g']=100*(out.endpoint_value/out.hpi-1)
    out['M']=out.groupby(['source','market','year'])['g'].transform('mean')
    out['e']=out.g-out.M
    out['label_known_at']=pd.NA
    out['availability_status']='retrospective_unknown_release_vintage'
    require(not out.duplicated(KEYS).any(),'Duplicate target keys')
    require(out.label_available.eq(np.isfinite(out.g)).all(),'Label availability mismatch')
    means=out.groupby(['source','market','year']).e.mean().dropna()
    require(np.allclose(means,0,atol=1e-10),'Excess means not zero')
    return out


def calendar(panel,labels,universe_size):
    """Count-only diagnostic, no scores; viability uses 10 mature years, 50 roster ZIPs."""
    rows=[]
    for t in range(int(panel.year.min()),2021):
        at=panel.loc[panel.year.eq(t)]
        eligible=at.loc[at.roster_A]
        observed=labels.loc[labels.year.eq(t)&labels.label_available]
        mature=labels.loc[labels.label_available & (labels.endpoint_year<t)]
        n_years=mature.year.nunique()
        reasons=[]
        if n_years<10: reasons.append('fewer_than_10_mature_years')
        if len(eligible)<50: reasons.append('fewer_than_50_roster_ZIPs')
        rows.append({'origin':t,'universe':universe_size,'housing_rows':len(at),
                     'feature_incomplete':len(at)-len(eligible),'origin_only_roster':len(eligible),
                     'observed_labels':len(observed),'missing_labels':len(eligible)-len(observed),
                     'label_coverage_pct':100*len(observed)/len(eligible) if len(eligible) else np.nan,
                     'mature_years':n_years,'mature_rows':len(mature),
                     'latest_training_origin':mature.year.max() if len(mature) else np.nan,
                     'latest_training_endpoint':mature.endpoint_year.max() if len(mature) else np.nan,
                     'forecast_feasible':not reasons,'scored_count_floor_possible':len(observed)>=50,
                     'exclusion_reason':';'.join(reasons)})
    return pd.DataFrame(rows)


def self_test():
    geo=pd.DataFrame({'zip_code':['55001','55002'],'latitude':[45.,45.], 'longitude':[-93.,-93.],
                      'distance_minneapolis':[1.,2.],'distance_st_paul':[2.,1.],'distance_min':[1.,1.]})
    h=pd.DataFrame([(z,y,100*(1.03**(y-1980))) for z in geo.zip_code for y in range(1980,2026)
                    if not (z=='55002' and y in [1998,2025])],columns=['zip_code','year','hpi'])
    p=build_panel(h,geo); l=attach_labels(p); c=calendar(p,l,2)
    require(not p.loc[p.zip_code.eq('55002')&p.year.eq(2000),'roster_A'].iloc[0],'Skipped year incorrectly accepted')
    require(p.loc[p.zip_code.eq('55002')&p.year.eq(2020),'roster_A'].iloc[0],'Future missing changed roster')
    require(not l.loc[l.zip_code.eq('55002')&l.year.eq(2020),'label_available'].iloc[0],'Missing endpoint filled')
    require(c.loc[c.origin.eq(2020),'latest_training_origin'].iloc[0]==2014,'Wrong maturity origin')
    require(c.loc[c.origin.eq(2020),'latest_training_endpoint'].iloc[0]==2019,'Wrong maturity endpoint')
    h2=h.copy(); h2.loc[h2.year.gt(2020),'hpi']*=2
    p2=build_panel(h2,geo)
    pd.testing.assert_frame_equal(p.loc[p.year.le(2020),KEYS+FEATURES_A+['roster_A']].reset_index(drop=True),
                                  p2.loc[p2.year.le(2020),KEYS+FEATURES_A+['roster_A']].reset_index(drop=True))
    require(np.isclose(p.loc[p.zip_code.eq('55001')&p.year.eq(2020),'past_growth_5y'].iloc[0],100*(1.03**5-1)),'Growth formula')
    require(np.isclose(p.loc[p.zip_code.eq('55001')&p.year.eq(2020),'volatility_5y'].iloc[0],0,atol=1e-10),'Volatility formula')
    try: build_panel(pd.concat([h,h.iloc[:1]]),geo)
    except RuntimeError: pass
    else: raise RuntimeError('Duplicate input not rejected')
    print('Synthetic tests: exact lags, missing endpoint, maturity, future perturbation, growth, volatility, duplicate keys PASS')


def main(root, runner):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('e01_reviewed_runner',runner)
    replay=importlib.util.module_from_spec(spec); spec.loader.exec_module(replay)
    run=Path(tempfile.mkdtemp(prefix='E02_panel_')).resolve()
    stage=run/'frozen'; stage.mkdir()
    print('Private run directory:',run,flush=True)
    _,notebook,nbhash=replay.read_reviewed_notebook(root,None)
    originals,copies,manifests=replay.prepare(root,stage)
    print('Preflight: frozen originals and copies 35/35; reviewed source 123/123',flush=True)
    sys.addaudithook(replay.block_network)
    self_test()
    try:
        geo=geography(pd.read_csv(stage/'2025_Gaz_zcta_national.zip',sep='|',compression='zip',dtype={'GEOID':str}))
        hpi=pd.read_csv(stage/'hpi_at_zip5.csv',dtype={'zip_code':str})
        # Use the same verified cache as E01. No regeneration, no new source.
        panel=build_panel(hpi,geo)
        require(len(geo)==155 and len(panel)==6340 and panel.zip_code.nunique()==145,'E01 counts differ; stop')
        panel.to_csv(run/'FHFA_A_panel_PRIVATE.csv',index=False)
        # Write and fingerprint roster before accessing any future endpoint in target construction.
        frozen=panel[KEYS+['roster_A','exclusion_reason','reporting_cutoff','known_at','availability_status']].copy()
        roster_path=run/'FHFA_A_roster_PRIVATE.csv'; frozen.to_csv(roster_path,index=False)
        roster_hash=replay.digest(roster_path)
        labels=attach_labels(panel)
        require(replay.digest(roster_path)==roster_hash,'Frozen roster modified')
        labels.to_csv(run/'FHFA_5y_targets_PRIVATE.csv',index=False)
        cal=calendar(panel,labels,len(geo)); cal.to_csv(run/'E02_annual_coverage.csv',index=False)
        feasible=cal.loc[cal.forecast_feasible]
        potential=feasible.loc[feasible.scored_count_floor_possible]
        print('Geography:',len(geo),'ZIPs')
        print('FHFA valid annual rows:',len(panel),'ZIPs:',panel.zip_code.nunique())
        print('FHFA reference years:',panel.year.min(),'-',panel.year.max())
        print('Configuration A predictors:',len(FEATURES_A))
        print('A-eligible ZIP-years:',int(panel.roster_A.sum()))
        print('Exact-lag and unique-key checks: PASS')
        print('Forecast-feasible annual origins:',len(feasible))
        print('Feasible origins with >=50 observed labels:',len(potential))
        print('First/last forecast-feasible origin:',feasible.origin.min(),feasible.origin.max())
        print('\nPRIMARY CALENDAR — FEASIBILITY ONLY')
        cols=['origin','housing_rows','origin_only_roster','observed_labels','missing_labels','mature_years','mature_rows','forecast_feasible']
        print(cal.loc[cal.origin.isin(range(1995,2021,5)),cols].to_string(index=False))
        print('\nFIXED FIVE-YEAR OFFSET COUNTS (potential windows, not scored)')
        for offset in range(5):
            print(f'Offset {offset}: {int(((potential.origin-1995)%5==offset).sum())}')
        print('Model fitting: NONE; performance metrics: NONE')
        (run/'run_metadata_PRIVATE.json').write_text(json.dumps({'experiment':'E02.1','base':'2563de400b836ac4d74c67f8abbcc50d699943b2','python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'pandas':pd.__version__,'command':sys.argv,'script_sha256':replay.digest(Path(__file__).resolve()),'runner_sha256':replay.digest(runner),'roster_sha256':roster_hash,'input_hashes':{p.name:r['sha256'] for p,r in originals}},indent=2),encoding='utf-8')
    finally:
        for p,r in originals+copies: replay.verify(p,r)
        for p,q,h in manifests: require(replay.digest(p)==replay.digest(q)==h,'Manifest modified')
        require(replay.digest(notebook)==nbhash,'Original notebook modified')
        print('Postflight: original and staged 35/35; notebook and manifests unchanged')
    print('Overall: PASS')
    print('Private run directory:',run)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path.cwd()); ap.add_argument('--runner',type=Path)
    ap.add_argument('--self-test',action='store_true'); args=ap.parse_args()
    if args.self_test: self_test()
    else:
        if args.runner is None: ap.error('--runner is required')
        main(args.root.resolve(),args.runner.resolve())
