"""DR-09.09 local-only vision comparison contract; no actual model calls."""
import copy
import subprocess
import unittest
from unittest.mock import patch
from evals.reader import ocr_vision_probe as p
from src.alina_reader.core import ReaderError

class VisionProbeTests(unittest.TestCase):
    def info(self,v="B"):
        m,pre=p.MODELS[v]
        return {"model":m,"digest":pre+"a"*(64-len(pre)),"vision":True}

    def tags(self,v="B"):
        i=self.info(v)
        return {"models":[{"name":i["model"],"digest":i["digest"],"size":6000000000,"details":{"format":"gguf"}}]}

    def test_installed_checks_digest_and_size(self):
        m,pre=p.MODELS["B"]
        self.assertEqual(p.installed(self.tags(),m,pre),self.info()["digest"])
        for key,val in (("digest","f"*64),("remote_host","cloud"),("size",1),("details",None)):
            t=self.tags();t["models"][0][key]=val
            with self.assertRaises(p.Blocked): p.installed(t,m,pre)

    def test_model_requires_vision(self):
        with patch.object(p,"api",side_effect=[self.tags(),{"capabilities":["completion"]}]):
            with self.assertRaises(p.Blocked): p.model_info(*p.MODELS["B"])

    def test_cloud_marker_refused(self):
        with patch.object(p,"api",side_effect=[self.tags(),{"capabilities":["vision"],"remote_model":"remote"}]):
            with self.assertRaises(p.Blocked): p.model_info(*p.MODELS["B"])

    def test_no_other_model_eviction(self):
        with patch.object(p,"api",return_value={"models":[{"name":"other","digest":"f"*64}]}):
            with self.assertRaises(p.Blocked): p.idle_for()

    def test_endpoint_and_redirect_refused(self):
        with self.assertRaises(p.Blocked): p.api("/api/pull",{"model":"x"})
        with self.assertRaises(p.Blocked): p.NoRedirect().redirect_request(None,None,None,None,None,None)

    def test_gpu_budget(self):
        with patch.object(p.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"12288, 10000\n","")):
            self.assertEqual(p.gpu_check()["free_mib"],10000)
        with patch.object(p.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"12288, 5000\n","")):
            with self.assertRaises(p.Blocked): p.gpu_check()

    def test_transcribe_only_fixed_prompt_and_image(self):
        info=self.info();png=b"\x89PNG\r\n\x1a\nexample"
        reply={"model":info["model"],"done":True,"done_reason":"stop","message":{"content":"S = 5."},"eval_count":5}
        with patch.object(p,"api",side_effect=[{"models":[]},self.tags(),reply,self.tags()]) as call:
            text,counters=p.transcribe(png,info,last=True)
            self.assertEqual(text,"S = 5.");self.assertEqual(counters,{"eval_count":5})
            body=call.call_args_list[2].args[1]
            self.assertEqual(body["messages"][0]["content"],p.PROMPT)
            self.assertEqual(body["keep_alive"],0)
            self.assertFalse(body["stream"])
            self.assertEqual(body["options"],p.OPTIONS)
            self.assertNotIn("tools",body)

    def test_local_gpu_residency_is_required(self):
        info=self.info();png=b"\x89PNG\r\n\x1a\nexample"
        reply={"model":info["model"],"done":True,"done_reason":"stop","message":{"content":"S = 5."}}
        resident={"models":[{"name":info["model"],"digest":info["digest"],"size_vram":7000000000}]}
        with patch.object(p,"api",side_effect=[{"models":[]},self.tags(),reply,self.tags(),resident]):
            _,counters=p.transcribe(png,info)
            self.assertEqual(counters["resident_vram_bytes"],7000000000)
        resident["models"][0]["size_vram"]=0
        with patch.object(p,"api",side_effect=[{"models":[]},self.tags(),reply,self.tags(),resident]):
            with self.assertRaises(p.Blocked): p.transcribe(png,info)

    def test_incomplete_response_refused(self):
        info=self.info();reply={"model":info["model"],"done":True,"done_reason":"length","message":{"content":"S"}}
        with patch.object(p,"api",side_effect=[{"models":[]},self.tags(),reply]):
            with self.assertRaises(p.Blocked): p.transcribe(b"\x89PNG\r\n\x1a\nexample",info)

    def test_exact_except_newline_not_symbol(self):
        self.assertEqual(p.evaluate("S = 5.\n","S = 5.")["status"],"PASS")
        self.assertFalse(p.evaluate("S = 5.\n","S = 5.")["raw_exact"])
        self.assertEqual(p.evaluate("S = 5.\n","5 = 5.")["status"],"FAIL")
        self.assertEqual(p.evaluate("S = 5.\n","S=5.")["status"],"FAIL")

    def matrix(self):
        refs={("X","PNG"):"S = 5.\n"};rows=[]
        for v in p.VARIANTS:
            row=dict(variant=v,fixture="X",format="PNG",reference_sha256=p.digest(refs[("X","PNG")].encode()),
                     input_sha256="a"*64,ocr_png_sha256="b"*64,pixel_sha256="c"*64,elapsed_s=1,
                     **p.evaluate(refs[("X","PNG")],"S = 5." if v=="B" else "5 = 5."))
            if v!="A":
                info=self.info(v);row.update(model=info["model"],model_digest=info["digest"])
            rows.append(row)
        return refs,rows

    def test_candidate_not_promotion(self):
        refs,r=self.matrix()
        result=p.summarize(r,refs)
        self.assertEqual(result["eligible_for_further_validation"],["B"])
        self.assertEqual(result["knowledge_handoff"],"BLOCKED")

    def test_no_candidate_for_missing_or_tampered(self):
        refs,r=self.matrix()
        bad=copy.deepcopy(r);bad[1]["pixel_sha256"]="f"*64
        with self.assertRaises(ValueError): p.summarize(bad,refs)
        bad=copy.deepcopy(r);bad[1]["model_digest"]="f"*64
        with self.assertRaises(ValueError): p.summarize(bad,refs)
        with self.assertRaises(ValueError): p.summarize(r[:-1],refs)
        r[-1]["status"]="BLOCKED"
        self.assertEqual(p.summarize(r,refs)["eligible_for_further_validation"],[])

    def test_blocked_matrix_all_inputs_generated_without_inference(self):
        with patch.object(p,"api",side_effect=p.Blocked("OLLAMA_UNAVAILABLE_OR_ERROR")) as api,patch.object(p,"setup",side_effect=ReaderError("OCR_LANGUAGE_MISSING",review=True)):
            r=p.run_matrix()
        self.assertEqual(len(r["rows"]),15)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertTrue(all(x["ocr_png_sha256"] for x in r["rows"]))
        self.assertTrue(all(x.args[0]!="/api/chat" for x in api.call_args_list))
