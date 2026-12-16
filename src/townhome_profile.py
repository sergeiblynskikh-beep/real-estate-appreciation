"""Dakota County F01. Private parcel snapshot audit. No price forecasts."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

from panel import geography, require

URL = ('https://gis2.co.dakota.mn.us/arcgis/rest/services/AGOL/'
       'DC_OL_DCPIAdvanced/MapServer/9/query')
WHERE = "DWELL_TYPE = 'TOWNHOUSE' OR USE1_DESC = 'RESIDENTIAL-TOWNHOUSE'"
FIELDS = ('OBJECTID,TAXPIN,P_CITY_ST_ZIP,MUNICIPALITY,DWELL_TYPE,USE1_DESC,HOME_STYLE,'
          'YEAR_BUILT,FNSHD_SF,BEDS,BATH,GAR_SF,PLAT_ID,SALE_DATE,SALE_YR,SALE_VALUE,'
          'SPECIAL_ASSESSMENTS,Update_Date,MULTI_BLDG,PENDING_NEW,Parcel_Status')


def query(**options):
    url = URL + '?' + urlencode(dict(where=WHERE, f='json', **options))
    for attempt in range(3):
        try:
            with urlopen(url, timeout=75) as response:
                data = json.load(response)
            require('error' not in data, 'County query failed')
            return data
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def fetch(folder):
    """Page through the county public Query API in a fixed order."""
    total = query(returnCountOnly='true')['count']
    rows = []
    while len(rows) < total:
        page = query(outFields=FIELDS, returnGeometry='false', orderByFields='OBJECTID ASC',
                     resultOffset=len(rows), resultRecordCount=2000)
        require(bool(page['features']), 'Unexpected empty page')
        rows.extend(r['attributes'] for r in page['features'])
        print('Parcel rows', len(rows), '/', total, flush=True)
    table = pd.DataFrame(rows)
    require(len(table) == total == query(returnCountOnly='true')['count'], 'Changing total')
    require(table.OBJECTID.is_unique and table.OBJECTID.is_monotonic_increasing,
            'Duplicate or unsorted results')
    require(set(table.columns) == set(FIELDS.split(',')), 'Unexpected county fields')
    table.to_csv(folder / 'parcels_PRIVATE.csv', index=False, mode='x')


def prior_counts(sales):
    """Count other parcels on the same plat in [date - 12 months, date)."""
    require(sales.TAXPIN.is_unique, 'Expected one snapshot per parcel')
    out = pd.Series(0, index=sales.index, dtype=int)
    for _, group in sales.groupby('PLAT_ID'):
        dates = group.day.sort_values()
        out.loc[dates.index] = (dates.searchsorted(dates, side='left') -
                                dates.searchsorted(dates - pd.DateOffset(years=1), side='left'))
    return out


def profile(d, zips):
    require(d.TAXPIN.notna().all() and d.TAXPIN.is_unique, 'Ambiguous parcel keys')
    zip5 = d.P_CITY_ST_ZIP.str.extract(r'(\d{5})(?:-\d{4})?\s*$')[0]
    dwelling = d.DWELL_TYPE.eq('TOWNHOUSE')
    use = d.USE1_DESC.eq('RESIDENTIAL-TOWNHOUSE')
    require((dwelling | use).all(), 'Unexpected classification')
    inside = zip5.isin(zips)
    base = d.loc[inside & dwelling & use].copy()
    stats = dict(rows=len(d), unknown_zip=int(zip5.isna().sum()),
                 outside=int((~inside & zip5.notna()).sum()), inside=int(inside.sum()),
                 both=len(base), dwelling_only=int((inside & dwelling & ~use).sum()),
                 use_only=int((inside & ~dwelling & use).sum()))
    for field in ('YEAR_BUILT','BEDS','BATH','FNSHD_SF','GAR_SF'):
        stats[field] = int(base[field].gt(0).sum())
    stats['style'] = int(base.HOME_STYLE.fillna('').str.strip().ne('').sum())
    stats['assessment_field'] = int(base.SPECIAL_ASSESSMENTS.notna().sum())
    base['day'] = pd.to_datetime(base.SALE_DATE, unit='ms', utc=True).dt.tz_localize(None).dt.normalize()
    require(base.day.dt.year.fillna(-1).eq(base.SALE_YR.fillna(-1)).all(), 'Year disagreement')
    window = base.SALE_YR.between(2015, 2025) & base.SALE_VALUE.gt(0)
    stats['dated_positive'] = int(window.sum())
    stats['undated'] = int(base.day.isna().sum())
    stats['before'] = int(base.SALE_YR.lt(2015).sum())
    stats['after'] = int(base.SALE_YR.gt(2025).sum())
    stats['early_cohorts'] = {str(y): int((window & base.SALE_YR.le(y)).sum()) for y in (2015, 2020)}
    # Retain 2014 only for lookback. No confirmation of arm's length or as-of publication.
    full = base.loc[base.SALE_YR.between(2014, 2025) & base.SALE_VALUE.gt(0)].copy()
    ambiguous = full.duplicated(['PLAT_ID','day','SALE_VALUE'], keep=False)
    valid = (full.YEAR_BUILT.gt(0) & full.YEAR_BUILT.lt(full.SALE_YR) &
             full.PLAT_ID.str.fullmatch(r'\d{7}', na=False) & ~full.MULTI_BLDG.eq('Y') & ~ambiguous)
    pool = full.loc[valid].copy()
    pool['prior'] = prior_counts(pool)
    out = pool.loc[pool.SALE_YR.ge(2015)].copy()
    stats['retained'] = len(out)
    stats['plats'] = int(out.PLAT_ID.nunique())
    stats['cohorts_after_filters'] = {str(y): int(out.SALE_YR.le(y).sum()) for y in (2015, 2020)}
    yearly = pd.DataFrame(index=pd.Index(range(2015,2026), name='year'))
    yearly['dated'] = base.loc[window].groupby('SALE_YR').size()
    for label, mask in [('none',out.prior.eq(0)),('one_two',out.prior.between(1,2)),
                        ('three_plus',out.prior.ge(3))]:
        yearly[label] = out.loc[mask].groupby('SALE_YR').size()
    yearly = yearly.fillna(0).astype(int)
    require(yearly.dated.sum() == stats['dated_positive'] and
            yearly.iloc[:,1:].to_numpy().sum() == len(out), 'Unreconciled yearly counts')
    return stats, yearly


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('gazetteer', type=Path)
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    folder = args.folder
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'parcels_PRIVATE.csv'
    g = geography(pd.read_csv(args.gazetteer, compression='zip', sep='|', dtype={'GEOID':str}))
    require(len(g) == 155, 'Unexpected geography')
    if args.fetch:
        require(not path.exists(), 'Choose a new private folder')
        fetch(folder)
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, args.gazetteer)}
    d = pd.read_csv(path, dtype={'TAXPIN':str, 'PLAT_ID':str})
    stats, annual = profile(d, g.zip_code)
    stamp = pd.to_datetime(d.Update_Date, unit='ms', utc=True)
    metadata = dict(input_sha256=hashes, url=URL, where=WHERE, fields=FIELDS,
                    update_range=[str(stamp.min()), str(stamp.max())], counts=stats)
    (folder / 'profile_PRIVATE.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    annual.to_csv(folder / 'plat_coverage.csv')
    print('Snapshot only. No confirmed comparables or repeat sales inferred.')
    print(stats)
    print(annual.to_string())
    print(annual.sum().to_dict())


if __name__ == '__main__':
    main()
