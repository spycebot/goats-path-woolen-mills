# Tests

Run with `pytest` from the repo root (activate `venv` first).

`test_smoke.py` is a Sprint 0 baseline: it just asserts every currently-routed page (`app.py`) responds, and that an unknown path hits the custom 404 handler. It is intentionally minimal — Sprint 1 ("Platform Groundwork and Initial Test Suite") is where real coverage gets added.

The test requirements this suite is meant to satisfy are supposed to come from the link in `CLAUDE.md` ("The test requirements input is provided [here](https://test-requirements)"), but that URL isn't resolvable — it looks like a placeholder that was never filled in. Until a real source is supplied, this file and `test_smoke.py` are the only test-scope documentation that exists.
