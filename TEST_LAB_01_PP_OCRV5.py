"""ALINA LAB-01 / L01-EXP-001: offline contract tests; no real inference."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import RUN_LAB_01_PP_OCRV5 as pilot
from RUN_OCR_LINE_PILOT import CASES,FONTS,decode

class Lab01Test(unittest.TestCase):
    def yaml(self, chars):
        return json.dumps({'Global':{'model_name':'cyrillic_PP-OCRv5_mobile_rec'},'PostProcess':{'name':'CTCLabelDecode','character_dict':chars}}).encode()
    def test_ctc(self):
        chars=pilot.chars_from_yaml(self.yaml(['A','А']),4)
        self.assertEqual(decode([1,1,0,1,2,3],chars),'AAА ')
    def test_wrong_classes(self):
        with self.assertRaises(ValueError): pilot.chars_from_yaml(self.yaml(['A']),7)
    def test_duplicate(self):
        with self.assertRaises(ValueError): pilot.chars_from_yaml(self.yaml(['A','A']),4)
    def test_unicode(self):
        self.assertFalse(pilot.score('AB','АB')['exact']); self.assertEqual(pilot.score('AB','АB')['cer'],0.5)
    def test_summary(self):
        self.assertIsNone(pilot.summarize([])['macro_cer'])
        r={'id':'A','critical':True,'exact':False,'cer':1,'wer':1,'historical_exact':True,'inference_seconds':.1}
        self.assertEqual(pilot.summarize([r])['regressed_vs_small'],['A'])
    def test_parent(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'parent.zip'; cases=[]; rows=[]
            with zipfile.ZipFile(p,'w') as z:
                for c,t in CASES:
                    for f in FONTS:
                        name=f'{c}-{Path(f).stem}'; blob=name.encode(); z.writestr('inputs/'+name+'.png',blob)
                        cases.append({'id':name,'reference':t,'png_sha256':pilot.digest(blob)}); rows.append({'model':'small','id':name,'actual':t,'exact':True})
                z.writestr('REPORT.json',json.dumps({'stage':'DR-09.12C','status':'FAIL_LINE_PILOT','cases':cases,'rows':rows}))
            self.assertEqual(len(pilot.load_parent(p,pilot.sha(p))),16)
            with self.assertRaises(ValueError): pilot.load_parent(p,'0'*64)
    def test_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); pilot.report_bundle(root,{'status':'BLOCKED','rows':[],'error':'<unsafe>'})
            self.assertIn('&lt;unsafe&gt;',(root/'REPORT.html').read_text())
            with zipfile.ZipFile(root/'REPORT_BUNDLE.zip') as z:
                self.assertIsNone(z.testzip()); self.assertIn('SHA256SUMS.txt',z.namelist())

if __name__=='__main__': unittest.main(verbosity=2)
