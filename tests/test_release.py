import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT/'reports'/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


class Release(unittest.TestCase):
    def test_generated(self):
        from design import design
        c=design()
        with tempfile.TemporaryDirectory() as d:
            c.write(d)
            for f in Path(d).rglob('*'):
                if f.is_file(): self.assertEqual(f.read_bytes(),(ROOT/'views'/f.relative_to(d)).read_bytes())
        self.assertEqual(len(c.parts),104)
        self.assertEqual(c.ports,tuple('vdd g vref t0 t1 t2 t3 t4'.split()))
        meta=json.loads((ROOT/'reports/physical.json').read_text())
        self.assertEqual(meta['netlist_sha256'],hashlib.sha256(c.cell().spice().encode()).hexdigest())
        self.assertEqual(meta['erc_nTap_to_ground'],9)

    def test_trim(self):
        v=[float(r['vref_V']) for r in rows('trim')]
        self.assertEqual(len(v),32)
        self.assertTrue(all(a<b for a,b in zip(v,v[1:])))
        self.assertEqual(min(range(32),key=lambda i:abs(v[i]-1.2)),23)
        self.assertEqual([int(v,16) for v in (ROOT/'models/tt_mv.hex').read_text().split()],
                         [round(x*1000) for x in v])

    def test_limits(self):
        for name,count in dict(pvt=135,ac=270,tran=180,mc=128,mc_1001=128,mc_start=24,
                               mixed=20,post=15,stress=6,reduction=5).items():
            data=rows(name)
            self.assertEqual(len(data),count)
            for r in data:
                self.assertEqual(r['failures'],'',r)
                for key,limit in [('vmax',1.224),('tc_ppm',50),('iq_uA',30),('settle_us',100),
                                  ('line_mV_V',5),('delta_uV',100)]:
                    if key in r: self.assertLessEqual(float(r[key]),limit)
                for key,limit in [('vmin',1.176),('psrr_dB',50),('psrr_3p3_dB',50),('pm_est_deg',55)]:
                    if key in r: self.assertGreaterEqual(float(r[key]),limit)
        for name,first in [('mc',1),('mc_1001',1001)]:
            self.assertEqual([int(r['seed']) for r in rows(name)],list(range(first,first+128)))
        for name in ['connectivity','reduced']:
            self.assertEqual(len(rows(name)),5)
            for r in rows(name): self.assertEqual((r['devices'],r['nets']),('104','65'))

    def test_calibration_is_frozen(self):
        pvt=rows('pvt')
        codes={r['corner']:r['code'] for r in pvt}
        self.assertEqual(len(codes),45)
        self.assertEqual({(r['corner'],float(r['vdd'])) for r in pvt},
                         {(c,v) for c in codes for v in (3.,3.3,3.6)})
        for r in pvt+rows('ac')+rows('tran'):
            self.assertEqual(r['code'],codes[r['corner']])
        for r in rows('mixed'): self.assertEqual(r['code'],codes[r['model']])
        for r in rows('post'): self.assertEqual(r['code'],codes['tt_tt_tt'])
