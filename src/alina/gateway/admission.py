"""CMP-01.01 reference admission core; ALINA-CMP01-ALG01.

The transport adapter must validate HTTP framing and cap header allocation
before constructing Metadata. No socket parser or IAM is implemented here.
Instances are confined to a single asyncio event loop.
"""
from __future__ import annotations

import asyncio
import math
from dataclasses import dataclass
from typing import Awaitable, Callable
from uuid import uuid4


class Reject(Exception):
    """Redacted transport rejection."""

    def __init__(self, status: int):
        self.status = status
        super().__init__(f"HTTP {status}")


@dataclass(frozen=True, slots=True)
class Limits:
    body_max: int
    chunk_max: int
    concurrent_max: int
    timeout: float
    headers_max: int
    header_count_max: int

    def __post_init__(self) -> None:
        sizes = (self.body_max, self.chunk_max, self.concurrent_max,
                 self.headers_max, self.header_count_max)
        if any(type(v) is not int or v <= 0 for v in sizes):
            raise ValueError("invalid size or concurrency limit")
        if not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ValueError("invalid timeout")


@dataclass(frozen=True, slots=True)
class Metadata:
    method: str
    target: str
    header_bytes: int
    header_count: int
    media_type: str
    declared_length: int | None = None
    framing_valid: bool = True
    content_encoding: str = "identity"


class Envelope:
    """Owns one admission permit until the downstream pipeline releases it."""

    def __init__(self, meta: Metadata, body: bytes, release: Callable[[], None]):
        self.meta = meta
        self.body = body
        self.trace_id = uuid4().hex
        self._release = release

    def release(self) -> None:
        callback, self._release = self._release, None
        if callback is not None:
            callback()

    def __enter__(self) -> Envelope:
        return self

    def __exit__(self, *args: object) -> None:
        self.release()


Read = Callable[[int], Awaitable[tuple[bytes, bool]]]


class Admission:
    """Bounded byte counting, absolute timeout and nonblocking admission."""

    def __init__(self, limits: Limits):
        self.limits = limits
        self._active = 0

    @property
    def active(self) -> int:
        return self._active

    def _release(self) -> None:
        self._active -= 1

    async def admit(self, meta: Metadata, read: Read) -> Envelope:
        limits = self.limits
        loop = asyncio.get_running_loop()
        deadline = loop.time() + limits.timeout
        if not meta.framing_valid or any(
            type(v) is not int or v < 0
            for v in (meta.header_bytes, meta.header_count)
        ):
            raise Reject(400)
        if meta.header_bytes > limits.headers_max or meta.header_count > limits.header_count_max:
            raise Reject(431)
        if meta.target != "/jobs":
            raise Reject(404)
        if meta.method != "POST":
            raise Reject(405)
        if meta.media_type != "application/json" or meta.content_encoding != "identity":
            raise Reject(415)
        declared = meta.declared_length
        if declared is not None:
            if type(declared) is not int or declared < 0:
                raise Reject(400)
            if declared > limits.body_max:
                raise Reject(413)
        if self._active >= limits.concurrent_max:
            raise Reject(503)
        # No await between capacity check and increment: one event loop only.
        self._active += 1
        transferred = False
        try:
            buffer = bytearray()
            complete = False
            try:
                async with asyncio.timeout_at(deadline):
                    while not complete:
                        if loop.time() >= deadline:
                            raise Reject(408)
                        chunk, complete = await read(limits.chunk_max)
                        if type(chunk) is not bytes or type(complete) is not bool:
                            raise Reject(400)
                        if len(chunk) > limits.body_max - len(buffer):
                            raise Reject(413)
                        if len(chunk) > limits.chunk_max or (not chunk and not complete):
                            raise Reject(400)
                        buffer.extend(chunk)
            except TimeoutError as exc:
                raise Reject(408) from exc
            if loop.time() >= deadline:
                raise Reject(408)
            if declared is not None and len(buffer) != declared:
                raise Reject(400)
            result = Envelope(meta, bytes(buffer), self._release)
            transferred = True
            return result
        finally:
            if not transferred:
                self._release()
