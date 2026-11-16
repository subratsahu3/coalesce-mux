import asyncio
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from coalesce_mux.core import SingleFlightGroup


class TestSingleFlightGroup(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.group = SingleFlightGroup()
        self.call_count = 0

    async def _mock_slow_fetch(self, val: str):
        self.call_count += 1
        await asyncio.sleep(0.02)
        return f"result_{val}"

    async def test_concurrent_calls_collapsed(self):
        # Fire 5 concurrent calls with same key
        tasks = [
            self.group.execute("user_10", self._mock_slow_fetch, "user_10")
            for _ in range(5)
        ]
        results = await asyncio.gather(*tasks)

        # All 5 get the same result
        self.assertEqual(len(results), 5)
        self.assertTrue(all(r == "result_user_10" for r in results))
        # But downstream function was executed EXACTLY ONCE!
        self.assertEqual(self.call_count, 1)

    async def test_distinct_keys_execute_independently(self):
        task1 = self.group.execute("k1", self._mock_slow_fetch, "k1")
        task2 = self.group.execute("k2", self._mock_slow_fetch, "k2")
        res1, res2 = await asyncio.gather(task1, task2)

        self.assertEqual(res1, "result_k1")
        self.assertEqual(res2, "result_k2")
        self.assertEqual(self.call_count, 2)

    async def test_exception_broadcast_to_all_callers(self):
        async def _failing_fetch():
            await asyncio.sleep(0.01)
            raise RuntimeError("Database connection timed out")

        tasks = [self.group.execute("fail_key", _failing_fetch) for _ in range(3)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        self.assertEqual(len(results), 3)
        for r in results:
            self.assertIsInstance(r, RuntimeError)
            self.assertEqual(str(r), "Database connection timed out")


if __name__ == "__main__":
    unittest.main()
