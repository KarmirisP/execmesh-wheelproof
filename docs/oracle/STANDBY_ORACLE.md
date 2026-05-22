# Standby Oracle

DAWN is the primary oracle.

Sunset is packaged as a disabled standby oracle. Do not run DAWN and Sunset as simultaneous active writers until leader election, advisory locking, or a proper failover database design is implemented.

Safe state:
- systemd service installed
- service disabled
- service inactive

Unsafe state:
- DAWN and Sunset both actively assigning jobs against the same database without leader election.
