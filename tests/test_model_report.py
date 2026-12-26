"""Recompute results when the recorded integration logs are in the checkout."""
from pathlib import Path
from integration.report import ROOT,decode,describe,contrast
import unittest,json,csv

class ModelReport(unittest.TestCase):
    def test_expected_contrast_on_artificial_inputs(self):
        rows=[dict(task=i,h=h,u=u,event=e,correct=h==u) for i in range(10)
              for h in ['en','ru'] for u in ['en','ru'] for e in ['revoke','restore']]
        self.assertEqual(contrast(rows)['d'],1)
        self.assertEqual(contrast(rows)['p'],2/1024)
    def test_archived_results(self):
        files=sorted(ROOT.glob("adapter-*.jsonl"))
        if not files:
            self.skipTest("No model trace in this checkout")
        models=json.loads(Path("configs/models.json").read_text())["models"]
        with (ROOT/'metrics.csv').open() as f:
            rows=list(csv.DictReader(f))
        for f in files:
            stats,records=decode(f)
            self.assertEqual(stats['model'],models[int(f.stem.split('-')[-1])])
            for g in [True,False]:
                result=describe([r for r in records if r['arm']=='history' and r['guard']==g])
                self.assertEqual(result['n'],120)
                ref=[r for r in rows if r["model"]==stats['model'] and r['guard']==str(g) and r['subset']=='history']
                self.assertEqual(len(ref),1)
                for k,v in result.items():
                    self.assertEqual(v,int(ref[0][k]))

    def test_rule_check_is_permission_only(self):
        from integration.report import rules_only
        r=rules_only()
        self.assertNotIn("clean",r)
        self.assertEqual(r["pairs"],60)
        self.assertEqual(r["n"],120)

    def test_archive_has_all_configured_models(self):
        config=json.loads(Path('configs/models.json').read_text())
        if 'revisions' not in config:
            self.skipTest('No archived manifest')
        self.assertEqual(set(config['models']),set(config['revisions']))
        self.assertEqual(sorted(ROOT.glob("adapter-*.jsonl")),
                         [ROOT/f"adapter-{i}.jsonl" for i in range(len(config["models"]))])

    def test_recompute_all_tables(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from shutil import copyfile
        from integration import report
        with TemporaryDirectory() as tmp:
            dest=Path(tmp)
            for path in ROOT.glob('adapter-*.jsonl'):
                copyfile(path,dest/path.name)
            with patch.object(report,'ROOT',dest):
                report.report()
            tables=list(dest.glob('*.csv'))
            self.assertEqual(len(tables),6)
            for table in tables:
                self.assertEqual(table.read_text(),(ROOT/table.name).read_text(),table.name)
