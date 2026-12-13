# CoalesceMux: Single-Flight Request Collapser

[![CI](https://github.com/subratsahu3/coalesce-mux/actions/workflows/ci.yml/badge.svg)](https://github.com/subratsahu3/coalesce-mux/actions/workflows/ci.yml)

**Live Interactive Web App:** [https://subratsahu3.github.io/coalesce-mux/](https://subratsahu3.github.io/coalesce-mux/)


A high-performance single-flight request coalescing gateway for Python `asyncio` applications, eliminating thundering herd and cache stampede storms.

## Features
- **Concurrent Inflight Collapsing:** $N$ simultaneous requests for the identical key result in exactly 1 downstream execution.
- **Multicast Exception Fanout:** Transparently broadcasts downstream failures to all concurrent callers without hung futures.
- **Pure Asyncio:** Zero thread locks, pure event-loop scheduling.

## Run Tests
```bash
python -m unittest discover -s tests -p "test_*.py"
```

## Author
Subrat Sahu (@subratsahu3) — subratsahu195@gmail.com
