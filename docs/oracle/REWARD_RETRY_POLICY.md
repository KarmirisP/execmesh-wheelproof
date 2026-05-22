# Reward Retry Policy

Accepted compute must never be lost because token minting failed.

Rules:
- Accepted proof/result rows are durable before minting.
- Mint attempts are idempotent.
- Each reward has a stable idempotency key: batch_id + worker_id + wallet + workload.
- Failed mint attempts remain pending and are retried with exponential backoff.
- Chain transaction hash is recorded after success.
- Failed attempts are never deleted automatically.

Operational states:
- pending
- submitted
- confirmed
- failed_retryable
- failed_terminal
