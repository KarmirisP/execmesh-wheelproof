# Database Replication Plan

Goal: prevent loss of customer jobs, accepted results, and reward state if the primary oracle host fails.

Phase 1:
- Nightly encrypted PostgreSQL dumps.
- WAL archiving to off-host storage.
- Manual restore runbook.

Phase 2:
- Streaming replication from DAWN to Sunset.
- Sunset as hot standby.
- Manual promotion only.

Phase 3:
- Leader election / advisory lock for active oracle.
- Health checks and controlled failover.
