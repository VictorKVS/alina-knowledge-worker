"""Pure architecture contract oracles, not runtime authorization or certification.

Inputs are already schema-valid records from a trusted test harness.
No DB, signatures, policy evaluation, network, or deployment is exercised.
"""
from datetime import datetime


def require(condition, code):
    if not condition:
        raise ValueError(code)


def coverage(result):
    pages = result["pages"]
    require(sorted(p["page"] for p in pages) == list(range(1, result["pages_total"] + 1)),
            "PAGE_COVERAGE")
    blocks = result["blocks"]
    index = {b["block_id"]: b for b in blocks}
    require(len(index) == len(blocks), "DUPLICATE_BLOCK")
    used = []
    for p in pages:
        for key in p["block_ids"]:
            require(key in index and index[key]["page"] == p["page"], "BLOCK_PAGE")
            require(index[key]["source"] == result["source"], "SOURCE_MISMATCH")
            used.append(key)
        if p["status"] == "PARSED":
            require(bool(p["block_ids"]), "EMPTY_PARSED_PAGE")
        elif p["status"] == "BLANK_VERIFIED":
            require(not p["block_ids"], "BLANK_HAS_BLOCKS")
        else:
            require(bool(p["defect_codes"]), "MISSING_DEFECT")
    require(sorted(used) == sorted(index), "UNMAPPED_BLOCK")
    if result["status"] == "COMPLETE":
        require(all(p["status"] != "REVIEW_REQUIRED" and not p["defect_codes"]
                    for p in pages), "INCOMPLETE_PARSE")


def index_ready(manifest):
    if manifest["status"] == "READY":
        require(manifest["indexed_count"] == manifest["expected_count"], "INDEX_COUNT")


def evidence_context(plan, context, current_epoch, current_policy):
    require(plan["kb"]["status"] == "PUBLISHED", "KB_NOT_PUBLISHED")
    require(context["plan_id"] == plan["plan_id"], "PLAN_MISMATCH")
    require(plan["revocation_epoch"] == context["revocation_epoch"] == current_epoch,
            "STALE_EPOCH")
    require(plan["policy_revision"] == context["policy_revision"] == current_policy,
            "STALE_POLICY")
    require(plan["kb"]["revocation_epoch"] == current_epoch, "STALE_KB_EPOCH")
    require(plan["kb"]["policy_revision"] == current_policy, "STALE_KB_POLICY")
    require(len(context["evidence"]) <= plan["budget"]["top_k"], "TOP_K")
    require(context["context_tokens"] <= plan["budget"]["max_context_tokens"], "TOKEN_LIMIT")
    for path in context["paths"]:
        require(len(path["node_ids"]) == len(path["edge_ids"]) + 1 and
                len(path["edge_ids"]) <= plan["budget"]["max_hops"], "PATH_LENGTH")
        require(path["policy_revision"] == current_policy and
                path["revocation_epoch"] == current_epoch, "STALE_PATH")
        require(all(g in context["evidence"] for g in path["grounds"]), "PATH_GROUND")


def approval(receipt, candidate_sha256, policy_revision, independent_reviewer_ids):
    require(receipt["status"] == "APPROVED" and receipt["critical_defects"] == 0,
            "REVIEW_NOT_APPROVED")
    require(receipt["reviewer_id"] != receipt["author_id"] and
            receipt["reviewer_id"] in independent_reviewer_ids, "REVIEW_NOT_INDEPENDENT")
    require(receipt["candidate_sha256"] == candidate_sha256, "CANDIDATE_CHANGED")
    require(receipt["policy_revision"] == policy_revision, "STALE_POLICY")


def memory_scope(memory, ctx, allowed_scope, now):
    require(all(memory[k] == ctx[k] for k in
                ("tenant_id", "principal_id", "purpose", "policy_revision")), "MEMORY_SCOPE")
    require(set(memory["scope"]).issubset(allowed_scope), "MEMORY_SCOPE")
    expires = datetime.fromisoformat(memory["expires_at"].replace("Z", "+00:00"))
    require(expires.tzinfo is not None and now.tzinfo is not None and now < expires,
            "MEMORY_EXPIRED")
    require(memory["kind"] == "UNVERIFIED_CONTEXT", "MEMORY_NOT_EVIDENCE")


def text_coverage(result, text_length):
    """Validate byte ranges against normalized, pinned text; end exclusive."""
    require(text_length >= 0, "TEXT_LENGTH")
    blocks = result["blocks"]
    require(len({b["block_id"] for b in blocks}) == len(blocks), "DUPLICATE_BLOCK")
    for b in blocks:
        require(b["source"] == result["source"], "SOURCE_MISMATCH")
        require(0 <= b["offset_start"] < b["offset_end"] <= text_length, "TEXT_RANGE")
    if result["status"] == "COMPLETE":
        require(not result["defect_codes"], "INCOMPLETE_PARSE")
        end = 0
        for b in sorted(blocks, key=lambda x: x["offset_start"]):
            require(b["offset_start"] <= end, "TEXT_GAP")
            end = max(end, b["offset_end"])
        require(end == text_length, "TEXT_GAP")
