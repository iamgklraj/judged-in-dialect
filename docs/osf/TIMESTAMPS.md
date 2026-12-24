# Timestamps of this packet (OpenTimestamps)

On 2026-10-18 at 22:47 UTC, every file in this folder except this note and README.md was
timestamped with OpenTimestamps (https://opentimestamps.org). Each `<file>.ots` is a proof that the
file existed, byte for byte, at that time. Only the files' SHA-256 digests were sent to the public
calendar servers; the contents stayed on this computer until they were posted.

Stamped separately after the packet:
- `preregistration-amendment-3-2026-10-19.md` and `amendment-3-implementation-notes-2026-10-19.md`:
  2026-10-20 03:30 UTC (23:30 EDT on 2026-10-19). This was right after the author adopted
  amendment 3, before any amended run started, and before any RQ1 confirmatory output or human
  label had been seen. The proofs were anchored in Bitcoin block 972253 (upgraded on 2026-10-20).
- `amendment-1-rq2-implementation-notes-2026-10-21.md`: 2026-10-21 12:46 UTC. It records the code for two RQ2 analyses that
  amendment 1 pre-specified but the pipeline lacked. It was stamped before any RQ2 output beyond the
  disclosed headline line was read, and before any human label was loaded.

- At stamping, the proofs carry the calendar servers' attestations. Within a few hours the
  calendars commit them to the Bitcoin blockchain, and `upgrade` then completes them.
- To verify a file, from the monorepo root:
  - `bash shared/ops/timestamp.sh upgrade <folder>/<file>.ots`
  - `bash shared/ops/timestamp.sh verify  <folder>/<file>.ots`
- Anyone can verify with the free `ots` client or at opentimestamps.org. They need the file and its
  `.ots` proof.

Do not edit any stamped file: its proof would no longer match. Post the stamped files and their
`.ots` proofs together, for example on OSF or as supplementary material.
