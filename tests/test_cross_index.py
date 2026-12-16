"""Run with python -m unittest discover -s tests -p test_cross_index.py."""
import json
import sys
import tempfile
from pathlib import Path
import unittest

import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cross_index
import cross_index_diagnostics


class CrossIndexTests(unittest.TestCase):
    def test_synthetic_invariants(self):
        cross_index.self_test()

    def test_diagnostic_invariants(self):
        cross_index_diagnostics.self_test()

    def test_recorded_run_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder).resolve()
            paths=(root/'panel run', root/'bench', root/'history')
            args=['cross_index.py','--history-run='+str(paths[2]),'--panel-run',str(paths[0]),
                  '--benchmark-run',str(paths[1])]
            meta=root/'metadata_PRIVATE.json'
            def save():
                meta.write_text(json.dumps(dict(experiment='E04.1-4',command=args)),encoding='utf-8')
            save()
            self.assertEqual(cross_index_diagnostics.prior_paths(root),paths)
            args.extend(['--panel-run','another'])
            save()
            with self.assertRaisesRegex(RuntimeError,'Ambiguous'):
                cross_index_diagnostics.prior_paths(root)

    def test_reconcile_agreement(self):
        frame=pd.DataFrame({'origin':[2019,2020],'overlap':[60.,80.],'rank':[float('nan'),.3]})
        check=cross_index_diagnostics.reconcile_metrics
        self.assertEqual(check(frame,frame.iloc[::-1],['origin']),4)
        with self.assertRaisesRegex(RuntimeError,'column mismatch'):
            check(frame,frame.drop(columns='rank'),['origin'])
        with self.assertRaisesRegex(RuntimeError,'Metric mismatch'):
            check(frame,frame.assign(overlap=60.),['origin'])
        with self.assertRaisesRegex(RuntimeError,'group mismatch'):
            check(frame,frame.iloc[:1],['origin'])


if __name__=='__main__':
    unittest.main()
