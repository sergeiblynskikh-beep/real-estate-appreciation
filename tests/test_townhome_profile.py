import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from townhome_profile import prior_counts, profile


class TownhomeTest(unittest.TestCase):
    def test_lookback(self):
        rows = pd.DataFrame(dict(TAXPIN=list('abcdef'), PLAT_ID=list('aaaaba'),
            day=pd.to_datetime(['2019-01-01','2019-01-02','2020-01-02','2020-01-02',
                                '2019-12-30','2020-01-03'])))
        self.assertEqual(prior_counts(rows).tolist(), [0,1,1,1,0,2])
        with self.assertRaises(RuntimeError):
            prior_counts(pd.concat([rows,rows]))

    def test_attrition(self):
        years = [2014,2015,2015,2015,2025,2025,2025]
        tab = pd.DataFrame(dict(TAXPIN=list('abcdefg'),PLAT_ID='1234567',
            P_CITY_ST_ZIP=['55001']*5+['55002',None], DWELL_TYPE='TOWNHOUSE',
            USE1_DESC='RESIDENTIAL-TOWNHOUSE', YEAR_BUILT=1999, BEDS=2,BATH=1,
            FNSHD_SF=900,GAR_SF=250,HOME_STYLE='ONE STORY',SPECIAL_ASSESSMENTS=0,
            SALE_YR=years, SALE_VALUE=[100,101,101,102,104,105,106],MULTI_BLDG='N',
            SALE_DATE=[pd.Timestamp(year=y,month=1,day=1).value//10**6 for y in years]))
        tab.loc[4,'YEAR_BUILT']=2025
        stats, annual = profile(tab,['55001'])
        self.assertEqual((stats['unknown_zip'],stats['outside'],stats['retained']),(1,1,1))
        self.assertEqual(annual.loc[2015].tolist(),[3,0,1,0])
        self.assertEqual(annual.loc[2025].tolist(),[1,0,0,0])
