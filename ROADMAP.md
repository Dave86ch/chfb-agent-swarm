# Roadmap

## Phase 0: Boundary And Docs

Status: now

Deliverables:

- separate project folder
- separate project documentation
- clear rule that `main` stays outside the lab
- factual snapshot of the current isolated project nodes

## Phase 1: Deterministic CHFb Kernel

Goal: mirror the current governor's deterministic claim-intent behavior exactly.

Deliverables:

- `intent-v0` spec derived from current `chfb-governor`
- canonical hash function matching current governor semantics
- golden tests for:
  - same input -> same hash
  - changed field -> changed hash
  - duplicate nonce + same intent -> idempotent
  - duplicate nonce + different intent -> reject
  - non-deterministic timestamp injection -> reject

Exit criteria:

- the side project can prove compatibility with the current governor intent model

## Phase 2: Local Quorum Protocol

Goal: prove that three agents can reason over one canonical intent.

Deliverables:

- local intent schema
- canonical hash function
- local round state machine
- `2-of-3` quorum rule
- append-only protocol journal
- coordinator/reviewer structured responses only
- initial artifact-ordering model separate from object hashing

Exit criteria:

- one full local roundtrip with deterministic replay from disk

## Phase 3: Instance Role Binding

Goal: bind the project twins to explicit lab roles.

Current target roles:

| Project alias | OpenClaw instance | Role |
| --- | --- | --- |
| `agent-1` | `second` | `coordinator` |
| `agent-2` | `third` | `reviewer-a` |
| `agent-3` | `fourth` | `reviewer-b` |

Deliverables:

- documented role identities
- per-instance operating instructions
- no channel transport required
- explicit mapping to the main project’s proposer/validator direction

Status:

- all three project nodes now exist
- role binding is documented
- protocol execution is not implemented yet

## Phase 4: Seal Observation And UTXO Attestation

Goal: connect the swarm to the existing local Bitcoin and RGB stack in a read-only way before any transfer execution.

Status: in progress

Harness components:

- Bitcoin Core regtest
- Esplora
- RGB proxy
- existing RGB contracts and wallet artifacts

Deliverables:

- define `seal-observation-v0`
- consume real contract IDs and anchor outpoints from the local harness
- coordinator derives read-only observation from real chain and artifact inputs
- reviewers validate against the same chain height and evidence references
- produce audit log for real observation rounds
- no wallet mutation
- include explicit stale-round rejection rules once round re-selection exists

Completed so far:

- first live observed artifact at `seal-observation/seal-observation/chfb-anchor-001.observed.json`
- first deterministic observation hash via `scripts/hash_seal_observation.py`
- first frozen golden vector at `test-vectors/seal-observation-v0/chfb-anchor-001.vector.json`
- first pinned observation task at `rounds/seal-observation/chfb-anchor-001.task.json`
- artifact classes documented as authoritative, derived, and development/debug

Next focus:

- reviewer-specific observation and report generation
- first agent-generated reviewer artifact from reviewer-local deterministic inputs
- certificate design once reviewer independence is working

Exit criteria:

- swarm completes real read-only seal observation rounds against the local harness

## Phase 5: Regtest Shadow Integration

Goal: connect the swarm to the existing local Bitcoin/RGB harness without granting it real treasury-like authority.

Harness components:

- Bitcoin Core regtest
- Esplora
- RGB proxy
- Alice/Bob wallets

Deliverables:

- consume real contract IDs and invoices from the local harness
- coordinator derives `intent-v0` from real claim-like inputs
- reviewers validate against real structured inputs
- produce audit log for real regtest rounds
- no shared wallet write access across reviewers
- begin testing round leadership, timeout, and re-selection semantics

Exit criteria:

- swarm completes real `shadow-regtest` rounds against the local harness

## Phase 6: Local Swarm Execution Owner Pilot

Goal: allow one swarm node to drive a real RGB action while reviewers remain read-only validators.

Deliverables:

- designate one execution-owner node
- test one Alice -> Bob RGB flow under swarm review
- preserve single-writer wallet discipline
- compare swarm decision record with actual regtest outcome
- map the execution-owner role directly to the main project’s proposer direction

Exit criteria:

- one end-to-end pilot transfer succeeds without violating the single-writer rule

## Phase 7: Memory And Policy

Goal: make the swarm useful across multiple rounds.

Deliverables:

- durable policy rules for review
- local project memory for decisions and invariants
- distinction between protocol log and distilled memory

## Phase 8: CHFb Governor Integration

Goal: attach the swarm to CHFb at the correct seam.

Primary target:

- integration behind `MintBackend`

Deliverables:

- swarm-backed mock execution backend
- feature-flagged integration path
- compatibility with current governor invariants
- migration path from current `intent-v0` alignment to future formal `intent-v1`

Exit criteria:

- CHFb can call the swarm as a coordination layer without changing the authority model

## Phase 9: External Transport

Goal: expose the swarm through external channels only after the local protocol is stable.

Possible transports:

- Nostr
- Telegram
- other chat or event channels

Rule:

- transport is an adapter layer, not the protocol

## Separate Research Track: Lightning

Lightning is explicitly not part of the first CHFb swarm roadmap.

Reason:

- the current CHFb seam is RGB governor logic
- the local Lightning docs are centered on LiT / Taproot Assets infrastructure
- mixing that into the first swarm milestone would confuse protocol boundaries

If explored later, it should be treated as a separate adapter or product path.
