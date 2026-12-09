"""CMP-01.02 / ALINA-CMP01-ALG02: trusted IAM boundary, not a token verifier."""
from __future__ import annotations

import asyncio
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Protocol


@dataclass(frozen=True, slots=True)
class ServerContext:
    principal_id: str
    tenant_id: str
    purpose: str
    policy_revision: str
    revocation_epoch: int
    trace_id: str


@dataclass(frozen=True, slots=True)
class DomainError:
    code: str
    trace_id: str


class IdentityRejected(Exception):
    def __init__(self, code: str, trace_id: str):
        self.error = DomainError(code, trace_id)
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class VerifiedSession:
    """Trusted adapter asserts credential verification and membership/purpose."""
    principal_id: str
    tenant_id: str
    purpose: str
    expires_at: datetime
    active: bool


@dataclass(frozen=True, slots=True)
class PolicySnapshot:
    tenant_id: str
    policy_revision: str
    revocation_epoch: int
    current: bool


class IAMAdapter(Protocol):
    async def verify(self, credential: bytes, tenant: str, purpose: str) -> VerifiedSession | None: ...
    async def policy(self, tenant: str) -> PolicySnapshot: ...


def _nonempty(value: object) -> bool:
    return type(value) is str and bool(value.strip())


class IdentityGate:
    def __init__(self, iam: IAMAdapter, *, timeout: float, credential_max: int,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        if not math.isfinite(timeout) or timeout <= 0 or type(credential_max) is not int or credential_max <= 0:
            raise ValueError("invalid identity limits")
        self.iam = iam
        self.timeout = timeout
        self.credential_max = credential_max
        self.clock = clock

    async def execute(self, credential: bytes, tenant: str, purpose: str, trace_id: str) -> ServerContext:
        # trace_id must originate from admission, never from public JSON.
        if not _nonempty(trace_id):
            raise ValueError("missing server trace")
        def reject(code: str) -> IdentityRejected:
            return IdentityRejected(code, trace_id)
        if (type(credential) is not bytes or not credential or len(credential) > self.credential_max
                or not _nonempty(tenant) or not _nonempty(purpose)):
            raise reject("DENIED")
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self.timeout
        try:
            async with asyncio.timeout_at(deadline):
                session = await self.iam.verify(credential, tenant, purpose)
                if session is None:
                    raise reject("DENIED")
                if not isinstance(session, VerifiedSession):
                    raise reject("BLOCKED")
                if (session.active is not True or not _nonempty(session.principal_id)
                        or session.tenant_id != tenant or session.purpose != purpose
                        or session.expires_at <= self.clock()):
                    raise reject("DENIED")
                snap = await self.iam.policy(session.tenant_id)
                if (not isinstance(snap, PolicySnapshot) or snap.current is not True
                        or snap.tenant_id != session.tenant_id or not _nonempty(snap.policy_revision)
                        or type(snap.revocation_epoch) is not int or snap.revocation_epoch < 0):
                    raise reject("BLOCKED")
                # Recheck expiry after the second await; resource policy is CMP-01.04.
                if session.expires_at <= self.clock():
                    raise reject("DENIED")
                if loop.time() >= deadline:
                    raise reject("BLOCKED")
                return ServerContext(session.principal_id, session.tenant_id, session.purpose,
                                     snap.policy_revision, snap.revocation_epoch, trace_id)
        except IdentityRejected:
            raise
        except Exception:
            # Do not expose adapter messages, credentials, or traceback chaining.
            raise reject("BLOCKED") from None
