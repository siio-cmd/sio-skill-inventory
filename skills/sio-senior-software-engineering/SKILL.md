---
name: sio-senior-software-engineering
description: Develop, debug and harden software with concrete requirements, architecture decisions, reproducible tests, secure integration and release verification.
---

# Senior Software Engineering
Inspect the actual checkout, entry point, runtime, dependencies and existing tests before edits. Capture the baseline and user-visible acceptance criteria. Preserve explicitly protected systems. Keep new experiments isolated and versioned.
- Reproduce defects with a minimal failing case; prefer root-cause repair over speculative changes. For new features, choose the simplest architecture supporting the actual scale, state, constraints and failure modes. Note tradeoffs and migration risks.
- Validate inputs at boundaries, use least privilege and avoid hidden side effects. Keep credentials outside source, check dependency provenance, avoid silent network calls and paid features. Add timeouts, clear errors and bounded retries. Handle idempotency, concurrent state and interrupted operations when relevant.
- Test normal, boundary, invalid, failure, recovery and restart cases. Use deterministic synthetic fixtures. For web/desktop apps, test the actual supported entry point and verify that the interface invokes real functionality, not a disconnected mock.
- Compare baseline vs changed behavior, review diff, run relevant regression tests and check accessibility/performance where relevant. Describe environment and tests that were not possible. Supply a rollback method and compatibility notes before any deployment.
Deliver working code, tests, concise usage instructions and a truthful status. A passing unit test or simulated response does not establish production readiness.
