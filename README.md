# ExecMesh

ExecMesh is a verifiable compute coordination layer for cryptographic workloads.

The current v0.4.2 release validates two live proof paths:

- **Seed-bound WheelProof**: workers cannot submit arbitrary primes; accepted witnesses are bound to seed, offset, candidate count, and digit length.
- **Spark MSM native-affine verification**: workers execute a BN254 MSM workload and submit affine coordinates verified by the oracle.

## v0.4.2 release status

Validated before packaging:

- WheelProof accepted by the oracle.
- Spark MSM accepted by the oracle.
- Worker reward wallet attribution fixed.
- Operator signer separated from reward wallet.
- Linux GUI worker package checksum verified.
- Windows GUI worker package checksum verified.
- Backup oracle package prepared as disabled standby.

See:

- `releases/v0.4.2/RELEASE_MANIFEST_v0.4.2.txt`
- `releases/v0.4.2/SHA256SUMS_final_v0.4.2.txt`

## Architecture

ExecMesh has four components:

1. **Oracle** — assigns jobs, verifies submissions, records accepted results.
2. **Workers** — Linux/Windows GUI clients that run cryptographic workloads.
3. **Data layer** — payload vectors and hashes used for MSM jobs.
4. **Reward layer** — records accepted work and retries token minting.

## Worker security model

Workers require only a public reward wallet.

The worker creates or uses a local operator signer internally. The reward wallet is what appears in accepted results and payout attribution. Users should never enter a private key into the public worker.

## Current release artifacts

Artifacts are stored externally and verified by SHA256 files in `releases/v0.4.2/`.

Public binary releases should be downloaded from the GitHub Releases page, not from repository source.

## Commercial pilot status

ExecMesh v0.4.2 is ready for pilot workloads and sample MSM/prover-adjacent jobs. Production SLA use requires database replication, monitored reward relayer retries, and a failover runbook.

## License

Patent Pending: US 63/923,732.

Contact: unbinder@msn.com
