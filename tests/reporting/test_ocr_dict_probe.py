"""DR-09.08: measurement, paired provenance and non-promotion tests."""
import copy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals.reader import ocr_dict_probe as probe
from evals.reader.format_probe import generate, digest
from src.alina_reader.core import ReaderError


class OCRDictTests(unittest.TestCase):
    def matrix(self, refs=None):
        refs=refs or {("TEST","PNG"):"S = 5.\n"}
        rows=[]
        for variant,disabled in probe.VARIANTS.items():
            for (name,fmt),ref in refs.items():
                rows.append(dict(variant=variant,fixture=name,format=fmt,disabled=list(disabled),
                                 reference_sha256=digest(ref.encode()),input_sha256="a"*64,
                                 ocr_png_sha256="b"*64,pixel_sha256="c"*64,elapsed_s=1,
                                 **probe.score(ref,ref if variant=="B" else "5 = 5.\n")))
        return refs,rows

    def test_exact_and_real_digit_not_substituted(self):
        for ref in ("S = 5.\n","5 = 5.\n"):
            self.assertEqual(probe.score(ref,ref)["status"],"PASS")
        self.assertEqual(probe.score("5 = 5.\n","S = 5.\n")["status"],"FAIL")

    def test_candidate_requires_exact_all_and_improvement(self):
        refs,rows=self.matrix()
        result=probe.summarize(rows,refs,True)
        self.assertEqual(result["eligible_for_further_validation"],["B"])
        self.assertEqual(result["production_promotion"],"NOT_PERFORMED")
        self.assertEqual(result["variants"]["B"]["fixed"],1)

    def test_no_candidate_without_model_hash(self):
        refs,rows=self.matrix()
        self.assertEqual(probe.summarize(rows,refs,False)["eligible_for_further_validation"],[])

    def test_paired_regression_detected(self):
        refs,rows=self.matrix({("A","PNG"):"S = 5.\n",("B","PNG"):"5 = 5.\n"})
        row=next(r for r in rows if r["variant"]=="B" and r["fixture"]=="B")
        row.update(probe.score(refs[("B","PNG")],"S = 5.\n"))
        result=probe.summarize(rows,refs,True)
        self.assertEqual(result["variants"]["B"]["regressed"],1)
        self.assertEqual(result["eligible_for_further_validation"],[])

    def test_matrix_missing_and_duplicate_refused(self):
        refs,rows=self.matrix()
        for bad in (rows[:-1],rows+[rows[0]]):
            with self.assertRaises(ValueError): probe.summarize(bad,refs,True)

    def test_raster_hash_mismatch_refused(self):
        refs,rows=self.matrix()
        rows[1]["pixel_sha256"]="d"*64
        with self.assertRaises(ValueError): probe.summarize(rows,refs,True)

    def test_forged_metrics_or_config_refused(self):
        refs,rows=self.matrix()
        for key,value in (("cer",0),("disabled",["unknown"]),("reference_sha256","x")):
            bad=copy.deepcopy(rows)
            bad[0][key]=value
            with self.assertRaises(ValueError): probe.summarize(bad,refs,True)

    def test_unavailable_view_blocks_candidate(self):
        refs,rows=self.matrix()
        rows[-1]["status"]="BLOCKED"
        result=probe.summarize(rows,refs,True)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertFalse(result["eligible_for_further_validation"])

    def test_cli_flags_no_reference(self):
        completed=subprocess.CompletedProcess([],0,b"tsv",b"")
        with patch.object(probe.subprocess,"run",return_value=completed) as call,patch.object(probe.ocr,"parse_tsv",return_value=[("5 = 5.\n",[1,1,5,5],99)]):
            for variant,disabled in probe.VARIANTS.items():
                self.assertEqual(probe.recognize(b"same",(10,10),"engine",variant),"5 = 5.\n")
                argv=call.call_args.args[0]
                self.assertEqual(argv,["engine","stdin","stdout","-l","rus+eng","--psm","6"]+
                                 [x for setting in disabled for x in ("-c",setting+"=0")]+["tsv"])
                self.assertEqual(call.call_args.kwargs["input"],b"same")

    def test_parameter_warning_fails_closed(self):
        with patch.object(probe.subprocess,"run",return_value=subprocess.CompletedProcess([],0,b"",b"Could not set option")):
            with self.assertRaises(ReaderError): probe.recognize(b"same",(10,10),"engine","D")

    def test_all_gold_raster_routes_real(self):
        gold=probe.fixtures()[("GOLD-001","PNG")]
        with tempfile.TemporaryDirectory() as d:
            for fmt in probe.GOLD_FORMATS:
                p=Path(d)/("test"+(".pdf" if fmt.startswith("PDF") else ".png" if fmt=="PNG" else ".jpg"))
                p.write_bytes(generate(fmt,gold))
                prefix,(raw,size,pixel)=probe.raster_input(p,fmt)
                self.assertTrue(raw.startswith(b"\x89PNG"))
                self.assertEqual(len(pixel),64)
                self.assertTrue(size[0]>0 and size[1]>0)
                self.assertEqual(prefix,"\n".join(gold.splitlines()[:4])+"\n" if fmt in ("PDF_REGION","PDF_MIXED") else "")

    def test_full_matrix_blocked_with_identical_input_hashes(self):
        with patch.object(probe,"setup",side_effect=ReaderError("OCR_LANGUAGE_MISSING",review=True)):
            r=probe.run_matrix()
        self.assertEqual(len(r["rows"]),52)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertTrue(all(x["reason"]=="OCR_LANGUAGE_MISSING" and x["ocr_png_sha256"] for x in r["rows"]))
        self.assertEqual(r["eligible_for_further_validation"],[])
