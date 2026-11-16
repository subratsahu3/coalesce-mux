"""CoalesceMux: Single-Flight Request Collapsing Engine."""

import asyncio
import inspect
from typing import Any, Callable, Dict


class SingleFlightGroup:
    """
    Suppresses duplicate concurrent calls to slow resources.
    Identical keys arriving concurrently share the execution of a single task.
    """

    def __init__(self):
        self._in_flight: Dict[str, asyncio.Future] = {}

    async def execute(self, key: str, fn: Callable, *args, **kwargs) -> Any:
        """
        Executes fn(*args, **kwargs) or joins existing in-flight future for the same key.
        Returns the resolved result or raises the exception to all waiters.
        """
        if key in self._in_flight:
            return await self._in_flight[key]

        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        self._in_flight[key] = future

        try:
            if inspect.iscoroutinefunction(fn):
                result = await fn(*args, **kwargs)
            else:
                result = fn(*args, **kwargs)
            future.set_result(result)
            return result
        except BaseException as exc:
            future.set_exception(exc)
            raise
        finally:
            self._in_flight.pop(key, None)
