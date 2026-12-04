from datetime import date
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from statistics_views import performance,monthly


class MetricsTests(unittest.TestCase):
    def test_pairs_before_medians_and_retains_gaps(self):
        payload="""date,source,server,filesize,md
2026-01-01,A,public,1048576,1
2026-01-01,A,onion,1048576,4
2026-01-01,B,public,1048576,3
2026-01-01,B,onion,1048576,8
2026-01-01,C,public,1048576,1000
2026-01-02,B,onion,1048576,2"""
        data=performance(payload,date(2026,1,1),date(2026,1,2))
        self.assertEqual(data['medium_public'],[2,None])
        self.assertEqual(data['medium_onion'],[6,None])
        self.assertEqual(data['medium_count'],[2,None])

    def test_fractions_and_invalid_values(self):
        payload="""date,source,server,timeouts,failures
2026-01-01,A,public,0.025,0
2026-01-01,A,onion,0.05,NA"""
        day=date(2026,1,1)
        self.assertEqual(performance(payload,day,day,True)['timeouts_public'],[2.5])
        self.assertRaises(ValueError,performance,payload.replace('0.025','1.1'),day,day,True)
        self.assertRaises(ValueError,performance,payload+'\n'+payload.splitlines()[1],day,day,True)

    def test_complete_month_coverage_and_zeros(self):
        values={'ca':{'relay':[0]*13+[70]*12+[None]*6+[99]*28},
                'xx':{'relay':[1]*24},'world':{'relay':[7]*31}}
        self.assertEqual(monthly(values,date(2026,1,1),date(2026,2,28)),
                         {'2026-01':{'relay':{'ca':[0,25]}}})
