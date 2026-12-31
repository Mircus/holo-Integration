# Host contract

The host selects a principal, purpose, expiry, allowed scope and read quota. A tool argument selects a document from a fixed map. Unknown identifiers return UNKNOWN_DOCUMENT before authorization and produce no policy event. Known identifiers go to the Samanvaya gateway. The fetch callback uses the exact resource submitted for authorization.

A refused request produces a decision record only. An allowed one adds start and finish records. A failed backend call consumes the reserved use and returns FAILED. Audit verification checks chain consistency. It cannot authenticate the host or establish completeness against an independently rewritten log.

## Boundaries

Use synthetic data. Identity is assumed, quotas live in memory, and each reader has a fresh mandate. A new process resets the example. A production host would need authenticated principals, isolated credentials, persistent quotas, protected logs and control of other routes to the data. Use a separate log per session.

## Extending the project

Keep host-specific dependencies optional. Add a host directory, a runnable command, and a test that observes a real effect. Update the index only after execution. Possible future interfaces include HTTP, MCP and container images. HyperCat could provide structured event histories for later examples.
