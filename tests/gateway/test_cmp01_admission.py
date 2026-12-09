"""Test-first oracles for ALINA-CMP01-ALG01; no network or real credentials."""
import asyncio
import unittest

from alina.gateway.admission import Admission, Limits, Metadata, Reject


class Reader:
    def __init__(self, chunks):
        self.chunks = iter(chunks)
        self.calls = 0

    async def read(self, limit):
        self.calls += 1
        return next(self.chunks, (b'', True))


class AdmissionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.gate = Admission(Limits(4, 2, 1, 1.0, 32, 4))
        self.meta = Metadata('POST', '/jobs', 4, 1, 'application/json')

    async def test_exact_limit_and_release(self):
        result = await self.gate.admit(self.meta, Reader([(b'ab', False), (b'cd', True)]).read)
        self.assertEqual(result.body, b'abcd')
        self.assertEqual(self.gate.active, 1)
        result.release()
        result.release()
        self.assertEqual(self.gate.active, 0)

    async def test_actual_over_limit(self):
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(self.meta, Reader([(b'ab', False), (b'cd', False), (b'e', True)]).read)
        self.assertEqual(cm.exception.status, 413)
        self.assertEqual(self.gate.active, 0)

    async def test_declared_over_limit(self):
        reader = Reader([])
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(Metadata('POST', '/jobs', 4, 1, 'application/json', 5), reader.read)
        self.assertEqual(cm.exception.status, 413)
        self.assertEqual(reader.calls, 0)

    async def test_incomplete(self):
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(Metadata('POST', '/jobs', 4, 1, 'application/json', 4), Reader([(b'a', True)]).read)
        self.assertEqual(cm.exception.status, 400)

    async def test_timeout(self):
        gate = Admission(Limits(4, 2, 1, .01, 32, 4))
        async def slow(limit):
            await asyncio.sleep(1)
            return b'', True
        with self.assertRaises(Reject) as cm:
            await gate.admit(self.meta, slow)
        self.assertEqual(cm.exception.status, 408)
        self.assertEqual(gate.active, 0)

    async def test_media(self):
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(Metadata('POST', '/jobs', 4, 1, 'text/plain'), Reader([]).read)
        self.assertEqual(cm.exception.status, 415)

    async def test_overload(self):
        result = await self.gate.admit(self.meta, Reader([]).read)
        try:
            with self.assertRaises(Reject) as cm:
                await self.gate.admit(self.meta, Reader([]).read)
            self.assertEqual(cm.exception.status, 503)
        finally:
            result.release()

    async def test_cancel(self):
        entered = asyncio.Event()
        async def stuck(limit):
            entered.set()
            await asyncio.Event().wait()
        task = asyncio.create_task(self.gate.admit(self.meta, stuck))
        await entered.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(self.gate.active, 0)

    async def test_bad_framing(self):
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(Metadata('POST', '/jobs', 4, 1, 'application/json', framing_valid=False), Reader([]).read)
        self.assertEqual(cm.exception.status, 400)

    async def test_adapter_no_progress(self):
        with self.assertRaises(Reject) as cm:
            await self.gate.admit(self.meta, Reader([(b'', False)]).read)
        self.assertEqual(cm.exception.status, 400)
        self.assertEqual(self.gate.active, 0)
