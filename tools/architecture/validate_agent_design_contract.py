#!/usr/bin/env python3
"""FATHER ALINA / REFERENCE DESIGN CONTRACT, not production IAM.

Pure fail-closed consistency checks for an approved AgentDesignManifest
and an AgentBinding at a known UTC instant. Authentication, signatures,
authoritative tenant ownership, rights lineage and database transactions
are NOT performed by this module and MUST be enforced by production code.
"""
from datetime import datetime, timezone

class ContractDenied(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code=code

def require(cond: bool, code: str) -> None:
    if not cond:
        raise ContractDenied(code)

def _time(value: str) -> datetime:
    try:
        dt=datetime.fromisoformat(value.replace("Z","+00:00"))
        require(dt.tzinfo is not None,"BAD_EXPIRY_TIME")
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ContractDenied("BAD_EXPIRY_TIME") from exc

def validate_agent_design(design: dict) -> bool:
    """Return true only for a consistent, APPROVED design tuple."""
    try:
        kb=design["kb_version"]
        prompt=design["prompt_version"]
        rag=design["rag_profile_version"]
        require(design["status"]=="APPROVED","DESIGN_NOT_APPROVED")
        require(kb["status"]=="PUBLISHED","KB_NOT_PUBLISHED")
        require(prompt["status"]=="APPROVED","PROMPT_NOT_APPROVED")
        require(rag["status"]=="APPROVED","RAG_NOT_APPROVED")
        require(bool(kb["review_receipt_id"]),"KB_REVIEW_MISSING")
        require(bool(design["evaluation_receipt_id"]),"EVAL_MISSING")
        require(rag["kb_id"]==kb["kb_id"],"RAG_KB_ID_MISMATCH")
        require(rag["kb_version"]==kb["version"],"RAG_KB_VERSION_MISMATCH")
        require(rag["policy_revision"]==kb["policy_revision"],"RAG_POLICY_MISMATCH")
        require(design["policy_revision"]==kb["policy_revision"],"DESIGN_POLICY_MISMATCH")
        require(kb["revocation_epoch"]>=0,"KB_REVOCATION_EPOCH_INVALID")
        return True
    except (KeyError, TypeError, AttributeError) as exc:
        raise ContractDenied("MISSING_OR_INVALID_FIELD") from exc

def validate_agent_binding(design: dict,binding: dict,principal_id: str,
                           purpose: str,now_utc: datetime) -> bool:
    """Consistency only, not policy permission proof or token verification."""
    validate_agent_design(design)
    try:
        require(now_utc.tzinfo is not None,"UNTRUSTED_TIME")
        kb=design["kb_version"]
        require(binding["agent_id"]==design["agent_id"],"AGENT_ID_MISMATCH")
        require(binding["kb_id"]==kb["kb_id"],"BINDING_KB_ID_MISMATCH")
        require(binding["kb_version"]==kb["version"],"BINDING_KB_VERSION_MISMATCH")
        require(binding["tenant_id"]==kb["tenant_id"],"TENANT_MISMATCH")
        require(binding["policy_revision"]==kb["policy_revision"],"BINDING_POLICY_MISMATCH")
        require(binding["principal_id"]==principal_id,"PRINCIPAL_MISMATCH")
        require(binding["purpose"]==purpose,"PURPOSE_MISMATCH")
        require(_time(binding["expires_at"])>now_utc.astimezone(timezone.utc),
                "EXPIRED_BINDING")
        require(bool(binding["permitted_scope"]),"EMPTY_SCOPE")
        return True
    except (KeyError, TypeError, AttributeError) as exc:
        raise ContractDenied("MISSING_OR_INVALID_FIELD") from exc
