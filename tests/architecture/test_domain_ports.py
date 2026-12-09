"""Domain-port contract gate; structural fixtures and pure cross-record oracles only."""
import copy
import importlib.util
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "docs/architecture/contracts"
SCHEMA = json.loads((D / "alina-core-draft.schema.json").read_text(encoding="utf-8"))
PORTS = json.loads((D / "alina-domain-ports.json").read_text(encoding="utf-8"))["ports"]
DEFS = SCHEMA["$defs"]
spec = importlib.util.spec_from_file_location("oracles", ROOT / "tools/architecture/validate_domain_invariants.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def valid(name, payload):
    schema = {"$schema": SCHEMA["$schema"], "$defs": DEFS, "$ref": "#/$defs/" + name}
    return Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(payload)


def sample(schema):
    """Minimal structural fixture, not a semantically valid business transaction."""
    if "$ref" in schema:
        return sample(DEFS[schema["$ref"].split("/")[-1]])
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    if "oneOf" in schema:
        return sample(schema["oneOf"][0])
    kind = schema["type"]
    if kind == "object":
        data = {k: sample(schema["properties"][k]) for k in schema["required"]}
        # Minimal choice avoids dependent approval/coverage conditions in generic test.
        if data.get("status") == "FOUND" and "evidence" in data:
            data["evidence"] = [sample(DEFS["EvidenceLink"])]
        if data.get("kind") == "OBSERVATION" and "evidence" in data:
            data["evidence"] = [sample(DEFS["EvidenceLink"])]
        return data
    if kind == "array":
        return [sample(schema["items"]) for _ in range(schema.get("minItems", 0))]
    if kind == "integer":
        return schema.get("minimum", 0)
    if kind == "boolean":
        return False
    if schema.get("format") == "date-time":
        return "2027-01-01T00:00:00Z"
    if "pattern" in schema:
        return "a" * 64
    return "sample"


def fixture(name):
    return sample(DEFS[name])


class DomainPortTests(unittest.TestCase):
    def test_schema_and_exact_trace_coverage(self):
        Draft202012Validator.check_schema(SCHEMA)
        self.assertEqual([p["component"] for p in PORTS],
                         [f"CMP-{i:02d}" for i in range(1, 19)])
        tz = (ROOT / "docs/04_TECHNICAL_SPECIFICATION.md").read_text(encoding="utf-8")
        rows = [r.split("|") for r in tz.splitlines() if r.startswith("| TZ-M")]
        for p in PORTS:
            expected = [r[1].strip() for r in rows if p["component"] in r[3]]
            self.assertEqual(p["requirements"], expected)
            self.assertTrue(set(x.replace("M", "T") for x in expected) <= set(p["tests"]))
        self.assertEqual({t for p in PORTS for t in p["tests"]},
                         {f"TZ-T{i:02d}" for i in range(1, 17)})

    def test_each_request_requires_server_context_and_closed_fields(self):
        for p in PORTS:
            with self.subTest(port=p["component"]):
                name = p["request"]
                good = fixture(name)
                self.assertTrue(valid(name, good), name)
                bad = copy.deepcopy(good)
                del bad["ctx"]
                self.assertFalse(valid(name, bad))
                self.assertFalse(valid(name, {**good, "trusted_override": True}))
                bad = copy.deepcopy(good)
                del bad["ctx"]["tenant_id"]
                self.assertFalse(valid(name, bad))

    def test_each_result_exclusive_value_or_redacted_error(self):
        error = {"code": "DENIED", "trace_id": "trace-1"}
        for p in PORTS:
            with self.subTest(port=p["component"]):
                name = p["result"]
                good = fixture(name)
                self.assertTrue(valid(name, good), name)
                self.assertTrue(valid(name, {"ok": False, "error": error}))
                self.assertFalse(valid(name, {"ok": True, "error": error}))
                self.assertFalse(valid(name, {**good, "error": error}))
                self.assertFalse(valid(name, {"ok": False, "error": {**error, "secret": "x"}}))

    def test_budget_and_report_constraints(self):
        budget = fixture("RetrievalBudget")
        self.assertTrue(valid("RetrievalBudget", budget))
        for key, value in (("top_k",11), ("max_hops",3), ("timeout_ms",180001), ("max_context_tokens",2049)):
            self.assertFalse(valid("RetrievalBudget", {**budget, key:value}))
        claim = fixture("ReportClaim")
        self.assertTrue(valid("ReportClaim", claim))
        self.assertFalse(valid("ReportClaim", {**claim, "evidence":[]}))
        result = fixture("EvidenceContext")
        self.assertFalse(valid("EvidenceContext", {**result, "evidence":[]}))
        self.assertFalse(valid("EvidenceContext", {**result, "status":"NO_EVIDENCE"}))

    def test_parse_coverage_oracle(self):
        data = fixture("ParseResult")
        data["pages"] = [{"page":1,"status":"BLANK_VERIFIED","block_ids":[],"defect_codes":[]}]
        oracle.coverage(data)
        with self.assertRaisesRegex(ValueError, "PAGE_COVERAGE"):
            oracle.coverage({**data, "pages_total":2})
        with self.assertRaisesRegex(ValueError, "INCOMPLETE_PARSE"):
            oracle.coverage({**data, "pages":[{"page":1,"status":"REVIEW_REQUIRED","block_ids":[],"defect_codes":["OCR"]}]})

    def test_text_ranges_no_fake_page(self):
        data = fixture("TextParseResult")
        b = fixture("TextContentBlock")
        data["blocks"] = [b]
        self.assertTrue(valid("TextParseResult", data))
        self.assertFalse(valid("TextContentBlock", {**b, "page":1}))
        oracle.text_coverage(data, 1)
        with self.assertRaisesRegex(ValueError, "TEXT_GAP"):
            oracle.text_coverage(data, 2)
        with self.assertRaisesRegex(ValueError, "TEXT_RANGE"):
            oracle.text_coverage({**data, "blocks":[{**b, "offset_end":0}]}, 1)

    def test_index_count_oracle(self):
        data = fixture("IndexManifest")
        oracle.index_ready(data)
        with self.assertRaisesRegex(ValueError, "INDEX_COUNT"):
            oracle.index_ready({**data, "expected_count":1})

    def test_retrieval_epoch_and_budget_oracle(self):
        plan = fixture("RetrievalPlan")
        plan["kb"]["status"] = "PUBLISHED"
        ctx = fixture("EvidenceContext")
        ctx["context_tokens"] = 0
        oracle.evidence_context(plan, ctx, 0, "sample")
        with self.assertRaisesRegex(ValueError, "STALE_EPOCH"):
            oracle.evidence_context(plan, ctx, 1, "sample")
        with self.assertRaisesRegex(ValueError, "STALE_POLICY"):
            oracle.evidence_context(plan, ctx, 0, "new")
        with self.assertRaisesRegex(ValueError, "TOKEN_LIMIT"):
            oracle.evidence_context(plan, {**ctx, "context_tokens":2048}, 0, "sample")

    def test_path_ground_and_audit_redaction(self):
        plan = fixture("RetrievalPlan")
        plan["kb"]["status"] = "PUBLISHED"
        plan["budget"]["max_hops"] = 1
        ctx = fixture("EvidenceContext")
        ground = ctx["evidence"][0]
        path = fixture("GraphPathProof")
        path["node_ids"] = ["n1", "n2"]
        path["edge_ids"] = ["e1"]
        path["grounds"] = [ground]
        ctx["paths"] = [path]
        oracle.evidence_context(plan, ctx, 0, "sample")
        with self.assertRaisesRegex(ValueError, "PATH_GROUND"):
            oracle.evidence_context(plan, {**ctx, "paths":[{**path, "grounds":[{**ground, "source_id":"other"}]}]}, 0, "sample")
        with self.assertRaisesRegex(ValueError, "KB_NOT_PUBLISHED"):
            oracle.evidence_context({**plan, "kb":{**plan["kb"], "status":"REVOKED"}}, ctx, 0, "sample")
        audit = fixture("AuditEvent")
        self.assertTrue(valid("AuditEvent", audit))
        self.assertFalse(valid("AuditEvent", {**audit, "token":"SECRET_SENTINEL"}))

    def test_independent_approval_and_digest_oracle(self):
        r = {**fixture("EvaluationReceipt"), "reviewer_id":"reviewer"}
        oracle.approval(r, r["candidate_sha256"], r["policy_revision"], {"reviewer"})
        self.assertFalse(valid("EvaluationReceipt", {**r, "critical_defects":1}))
        with self.assertRaisesRegex(ValueError, "REVIEW_NOT_INDEPENDENT"):
            oracle.approval({**r,"author_id":"reviewer"}, r["candidate_sha256"], r["policy_revision"], {"reviewer"})
        with self.assertRaisesRegex(ValueError, "CANDIDATE_CHANGED"):
            oracle.approval(r, "b"*64, r["policy_revision"], {"reviewer"})

    def test_scoped_memory_oracle(self):
        m = fixture("SessionMemory")
        ctx = fixture("ServerContext")
        now = datetime(2026,12,8,tzinfo=timezone.utc)
        oracle.memory_scope(m, ctx, {"sample"}, now)
        with self.assertRaisesRegex(ValueError, "MEMORY_SCOPE"):
            oracle.memory_scope(m, {**ctx,"principal_id":"other"}, {"sample"}, now)
        with self.assertRaisesRegex(ValueError, "MEMORY_EXPIRED"):
            oracle.memory_scope(m, ctx, {"sample"}, datetime(2027,1,1,tzinfo=timezone.utc))
        self.assertFalse(valid("SessionMemory", {**m,"kind":"VERIFIED_EVIDENCE"}))


if __name__ == "__main__":
    unittest.main()
