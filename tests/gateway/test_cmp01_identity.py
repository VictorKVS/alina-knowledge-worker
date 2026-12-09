import asyncio
import unittest
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from alina.gateway.identity import IdentityGate, IdentityRejected, VerifiedSession, PolicySnapshot

NOW = datetime(2026, 12, 9, tzinfo=timezone.utc)
SESSION = VerifiedSession("p1", "t1", "research", NOW + timedelta(minutes=5), True)
SNAP = PolicySnapshot("t1", "r1", 2, True)

class IAM:
    session = SESSION
    snapshot = SNAP
    async def verify(self, credential, tenant, purpose):
        return self.session
    async def policy(self, tenant):
        return self.snapshot

class IdentityTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.iam = IAM()
        self.gate = IdentityGate(self.iam, timeout=.05, credential_max=32, clock=lambda: NOW)
    async def call(self, credential=b"opaque", tenant="t1", purpose="research"):
        return await self.gate.execute(credential, tenant, purpose, "trace")
    async def reject(self, code, **kwargs):
        with self.assertRaises(IdentityRejected) as cm:
            await self.call(**kwargs)
        self.assertEqual(asdict(cm.exception.error), {"code":code,"trace_id":"trace"})
        self.assertNotIn("opaque", str(cm.exception))
    async def test_missing(self): await self.reject("DENIED", credential=b"")
    async def test_expired(self):
        self.iam.session = replace(SESSION, expires_at=NOW)
        await self.reject("DENIED")
    async def test_unverified(self):
        self.iam.session = None
        await self.reject("DENIED")
    async def test_tenant(self): await self.reject("DENIED", tenant="t2")
    async def test_purpose(self): await self.reject("DENIED", purpose="other")
    async def test_inactive(self):
        self.iam.session = replace(SESSION, active=False)
        await self.reject("DENIED")
    async def test_unavailable(self):
        async def fail(*args): raise OSError("opaque")
        self.iam.verify = fail
        await self.reject("BLOCKED")
    async def test_stale(self):
        self.iam.snapshot = replace(SNAP, current=False)
        await self.reject("BLOCKED")
    async def test_wrong_snapshot(self):
        self.iam.snapshot = replace(SNAP, tenant_id="t2")
        await self.reject("BLOCKED")
    async def test_timeout(self):
        async def slow(*args): await asyncio.sleep(1)
        self.iam.policy = slow
        await self.reject("BLOCKED")
    async def test_oversize(self): await self.reject("DENIED", credential=b"x"*33)
    async def test_valid(self):
        ctx = await self.call()
        self.assertEqual(asdict(ctx), dict(principal_id="p1",tenant_id="t1",purpose="research",policy_revision="r1",revocation_epoch=2,trace_id="trace"))
        with self.assertRaises(AttributeError): ctx.tenant_id="t2"
    async def test_bad_epoch(self):
        self.iam.snapshot = replace(SNAP, revocation_epoch=True)
        await self.reject("BLOCKED")
    async def test_cancel(self):
        entered=asyncio.Event()
        async def slow(*args):
            entered.set()
            await asyncio.Event().wait()
        self.iam.verify=slow
        task=asyncio.create_task(self.call())
        await entered.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError): await task
