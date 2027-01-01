import hashlib, json, statistics, time, platform, sys, os, ast, pathlib, sqlite3
import search, contradictions, parser, demo_grounding, keyword_Search
import alina_book2_contradiction_engine_mvp14b3 as book
from unittest import TestLoader, TextTestRunner
import test_search, io
def measure(fn,n=1000):
    t=[]
    for _ in range(n):
        start=time.perf_counter_ns(); fn(); t.append(time.perf_counter_ns()-start)
    return dict(n=n,median_us=round(statistics.median(t)/1000,3),p95_us=round(sorted(t)[int(.95*n)-1]/1000,3),min_us=round(min(t)/1000,3),max_us=round(max(t)/1000,3))
def classify(rows):
    tp=sum(e and a for e,a in rows); fp=sum(not e and a for e,a in rows); fn=sum(e and not a for e,a in rows); tn=sum(not e and not a for e,a in rows)
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
cases=[("RAG информация",True),("GPU видеопамять",True),("акваланг морская звезда",False),("?!",False),("RAG",True),("граф знаний",False)]
lex=[dict(query=q,expected=e,actual=bool(search.search(q)),hits=[x[1] for x in search.search(q)]) for q,e in cases]
cpairs=[("Policy requires approval.","Policy does not require approval.",True),("Policy requires approval.","Policy requires approval.",False),("Политика требует согласования.","Политика не требует согласования.",True),("Access is allowed.","Access is not allowed.",True),("The service is available.","The service is available in test.",False)]
cr=[dict(a=a,b=b,expected=e,actual=contradictions.detect_pair(a,b)) for a,b,e in cpairs]
idx=keyword_Search.KeywordSearch(":memory:")
idx.index_document("one","ALINA проверяет источники")
fts=[dict(query="ALINA",min_score=.1,expected=["one"],actual=[h.doc_id for h in idx.search("ALINA")]),dict(query="ALINA",min_score=-100,expected=["one"],actual=[h.doc_id for h in idx.search("ALINA",min_score=-100)])]
ground={"subject":"ALINA","predicate":"роль","object":"анализ","evidence":"ALINA: анализ","fragment_sha256":hashlib.sha256("ALINA: анализ".encode()).hexdigest(),"source_sha256":"a"*64,"locator":"p1","ref":"s1"}
gcases=[("match",[ground],"анализ","SUPPORTED"),("mismatch",[ground],"другое","UNSUPPORTED"),("ambiguous",[ground,dict(ground,object="поиск")],None,"UNCERTAIN"),("integrity",[dict(ground,fragment_sha256="b"*64)],None,"REJECTED")]
gr=[dict(case=c,expected=e,actual=demo_grounding.assess_fact("ALINA","роль",s,v)["status"]) for c,s,v,e in gcases]
book.regression_self_test()
suite=TestLoader().loadTestsFromModule(test_search); res=TextTestRunner(stream=io.StringIO()).run(suite)
try: compile(pathlib.Path("entity_extractor_advanced.py").read_bytes(),"entity_extractor_advanced.py","exec"); syntax={"status":"PASS"}
except SyntaxError as e: syntax={"status":"FAIL","type":type(e).__name__,"line":e.lineno,"message":e.msg}
p=parser.SourceParser(); chunks=p.chunk("  Альфа.\n\n  Бета.  ")
out={"scope":"developer smoke, synthetic examples, not holdout or qualification; timing warm calls only, no confidence intervals", "environment":{"python":sys.version,"platform":platform.platform(),"sqlite":sqlite3.sqlite_version},"energy_Wh":None,"energy_status":"N/A: /sys/class/powercap unavailable; nvidia-smi absent; no external meter","model_calls":0,"purchased_rub":0,"lexical":{"historical_tests_run":res.testsRun,"historical_tests_passed":res.testsRun-len(res.errors)-len(res.failures),"cases":lex,"document_hit_presence":classify([(x["expected"],x["actual"]) for x in lex]),"timing":measure(lambda:search.search("RAG"))},"ak01_contradictions":{"cases":cr,"metrics":classify([(x["expected"],x["actual"]) for x in cr]),"timing":measure(lambda:contradictions.detect_pair(cpairs[0][0],cpairs[0][1]))},"bookcraft":{"existing_self_test":"PASS","assertion_scenarios":4,"timing_whole_selftest":measure(book.regression_self_test)},"fts5":{"cases":fts,"timing_default":measure(lambda:idx.search("ALINA")),"timing_low_threshold":measure(lambda:idx.search("ALINA",min_score=-100))},"grounding":{"cases":gr,"timing":measure(lambda:demo_grounding.assess_fact("ALINA","роль",[ground],"анализ"))},"parser":{"input":"  Альфа.\n\n  Бета.  ","chunks":[vars(x) for x in chunks],"timing":measure(lambda:p.chunk("  Альфа.\n\n  Бета.  ")), "limitation":"no character offsets, trims whitespace"},"advanced_ner_syntax":syntax,"term_definition_span_f1":None,"qualification":"NOT_PERFORMED"}
print(json.dumps(out,ensure_ascii=False,indent=2))
