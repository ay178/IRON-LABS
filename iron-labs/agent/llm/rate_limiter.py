"""Token-bucket rate limiter for the Iron Labs endpoint."""
import asyncio
import time


class RateLimiter:
    def __init__(self, rate_per_sec: float = 5.0):
        self.rate = rate_per_sec
        self.tokens = rate_per_sec
        self.last = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            self.tokens = min(self.rate, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens < 1:
                await asyncio.sleep((1 - self.tokens) / self.rate)
                self.tokens = 0
            else:
                self.tokens -= 1


GLOBAL = RateLimiter(5.0)
