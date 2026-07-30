# Protocol

## Goal

Define the smallest believable inter-agent protocol for the swarm while staying coupled to the current CHFb governor.

This protocol is intentionally local-first and execution-agnostic.

## Artifact Classes

The side project currently uses a richer artifact set than the final runtime is
expected to keep. To avoid confusion, the protocol distinguishes three classes.

### 1. Authoritative Artifacts

These are the artifacts that matter for protocol validity:

- round task artifacts under `rounds/`
- reviewer outputs (`round.reviewed`) under `reviews/`
- future certificate artifacts once threshold evidence is formalized
- commit records that reference already-validated artifacts

Quorum validity must be derived from these artifacts and the active quorum rule.

### 2. Derived Artifacts

These are machine-generated summaries or checkpoints:

- live observed objects under `seal-observation/...observed*.json`
- deterministic comparison reports under `reports/`
- `round.decided` artifacts under `decisions/`

They are useful and often necessary, but they are not sovereign truth.

### 3. Development And Debug Artifacts

These artifacts exist to freeze and test the protocol while it is still being
designed:

- vectors under `test-vectors/`
- example JSON files used to define artifact shapes

They support reproducibility and implementation discipline, but they are not
live quorum authority.

## Authoritative Deterministic Kernel

The first authoritative protocol object is not a generic task envelope. It is the current CHFb governor claim intent.

The side project must treat that object as `intent-v0`.

Current direction from the main project:

- `intent-v0` is the current governor-aligned object
- `intent-v1` should become the formal future signable object
- artifact ordering and anti-rollback are a separate protocol layer from signable-object hashing

## Intent Versions

### `intent-v0` - Current Governor Derived

This version is derived from the current `chfb-governor` `compute_intent_hash` implementation.

Canonical fields:

- `epoch_id`
- `nonce`
- `contract_id`
- `snapshot_height`
- `snapshot_block_hash`
- `holder_key`
- `payout_units`
- `allowance_slice_id`
- `blinded_invoice`
- `issued_at`

This is the current source of truth for the side project until CHFb itself changes.

### `intent-v1` - Future Roadmap Target

This version should track the richer roadmap payload and likely add:

- `policy_hash`
- `claim_id`
- `destination`
- `expires_at` or a stronger chain-native expiry field such as `valid_until_block_height`

The side project should support migration from `intent-v0` to `intent-v1`, not invent a third unrelated model.

### `seal-observation-v0` - Read-Only Bitcoin/RGB Anchor Observation

This version is the first real integration object for the side project.

Canonical fields:

- `network`
- `contract_id`
- `anchor_txid`
- `vout`
- `outpoint`
- `confirmed`
- `block_height`
- `block_hash`
- `spent`
- `spender_txid`
- `wallet_ref`
- `evidence_refs`
- `observed_at_height`

Important rules:

- this object is read-only
- Bitcoin-side facts must come from a consistent chain view
- RGB-side truth is represented by explicit evidence references, not by Esplora alone

## Round Envelope

Agents still need a small protocol envelope around the protocol object for coordination metadata.

Example shape:

```json
{
  "protocol_version": "0.1",
  "project": "chfb-agent-swarm",
  "round_id": "2026-03-16T14:00:00Z-001",
  "object_type": "seal-observation-v0",
  "source_ref": "fixtures/seal-observation-001.json",
  "requested_action": "observe_and_review",
  "constraints": [
    "deterministic-hash-required",
    "2-of-3 quorum"
  ],
  "created_by_role": "coordinator",
  "created_at": "2026-03-16T14:00:00Z"
}
```

## Canonical Hash Rule

Each agent must compute the same intent hash from the same canonical `intent-v0` payload.

Rules:

- follow the current CHFb field order and field framing rules exactly
- do not substitute free-form JSON stringification for the governor's deterministic hashing semantics
- do not hash commentary or non-deterministic metadata
- reviewers must recompute, not trust the coordinator's hash blindly

Inference from current CHFb code:

- `issued_at` is acceptable because it is already a claim field
- a local wall-clock timestamp must never be injected into the hash
- `policy_hash` is not in `intent-v0` yet, but should be part of `intent-v1`

Compatibility rule:

- `intent-v0` must remain byte-compatible with the current CHFb `compute_intent_hash`
- do not add domain tags or extra framing to `intent-v0` unless CHFb itself versions that change

## Canonical Observation Hash Rule

Each agent must compute the same observation hash from the same canonical `seal-observation-v0` payload.

Rules:

- all reviewers must observe against the same indexed chain height or explicitly reject the round
- `outpoint` must exactly match `anchor_txid:vout`
- `spent` and `spender_txid` must be coherent
- `evidence_refs` must be explicit and stable
- Bitcoin chain facts and RGB evidence references must not be mixed into one ambiguous field
- reviewers must recompute, not trust the coordinator's observation hash blindly

Hashed fields:

- `network`
- `contract_id`
- `anchor_txid`
- `vout`
- `confirmed`
- `block_height`
- `block_hash`
- `spent`
- `spender_txid`
- `observed_at_height`

Validated but not hashed:

- `outpoint`

Provenance only, not hashed:

- `wallet_ref`
- `evidence_refs`

## Domain Separation Rule

New swarm-native hashes should use explicit domain separation.

Recommended construction:

- `SHA256(SHA256(tag) || SHA256(tag) || framed_fields)`

Where:

- `tag` is a UTF-8 textual context label
- `framed_fields` uses the same field-by-field length-prefixing style as current CHFb hashing

Current side-project tags:

- `chfb-agent-swarm/seal-observation-v0`

Planned future tags:

- `chfb-agent-swarm/intent-v1`
- `chfb-agent-swarm/policy-hash-v1`

Reason:

- avoid cross-context hash reuse
- keep future protocol objects explicit and versioned
- harden the swarm without breaking current CHFb `intent-v0` compatibility

## Reference Vectors

The side project should freeze known-good protocol examples as golden vectors.

Each vector should store:

- the exact object
- the exact hash scheme metadata
- the exact expected hash

Reason:

- future agent implementations must be able to reproduce the same digest
- future language ports must be checked against stable protocol artifacts
- mutable working files are not sufficient as protocol references

Current vector:

- `test-vectors/seal-observation-v0/chfb-anchor-001.vector.json`

## Message Types

### 1. `round.proposed`

Emitted by the coordinator.

Fields:

- `round_id`
- `object_type`
- `object`
- `object_hash`
- `coordinator_id`

### 2. `round.reviewed`

Emitted by each reviewer.

Fields:

- `round_id`
- `reviewer_id`
- `reviewer_instance`
- `object_type`
- `object_hash`
- `decision`: `approve` or `reject`
- `decision_code`
- `mismatches`
- optional `notes`

Reviewer responses should be machine-first.

Required protocol meaning should live in structured fields such as:

- `decision`
- `decision_code`
- `mismatches`
- `object_hash`

Free-form prose is optional and should never be the only source of protocol meaning.

### 3. `round.decided`

Emitted when threshold is reached or impossible.

Invariant:

- `round.decided` is a derived checkpoint, not sovereign authority.
- Any node with the referenced review artifacts and the active quorum rule must
  be able to recompute the same result independently.
- If `review_refs`, counts, or result do not match deterministic recomputation,
  the decision artifact is invalid.

Fields:

- `round_id`
- `object_type`
- `object_hash`
- `result`: `accepted`, `rejected`, or `timed_out`
- `result_code`
- `support_count`
- `reject_count`
- `review_refs`
- `mismatch_summary`
- optional `notes`

### 4. `round.committed`

Emitted when the decision is written to the shared project log.

Fields:

- `round_id`
- `object_type`
- `object_hash`
- `decision_ref`
- `committed_at`

### 5. `round.superseded`

Emitted when a stale proposal or stale round artifact is explicitly invalidated.

Fields:

- `round_id`
- `object_type`
- `object_hash`
- `replacement_round_id`
- `reason`

## State Machine

The minimum state machine is:

- `received`
- `normalized`
- `proposed`
- `reviewing`
- `accepted` or `rejected`
- `committed`

Timeout path:

- `proposed`
- `reviewing`
- `timed_out`

Re-selection path:

- `proposed`
- `timed_out`
- `superseded`
- new `round_id` or incremented `round_number`

## Default Quorum Rule

For the 3-agent lab:

- `2-of-3` approves => accept
- `2` rejects => reject
- timeout before threshold => timed out

## Ordering And Anti-Rollback

Ordering is a separate layer from object hashing.

This side project should track the main project’s current direction here:

- do not rely on a weak local monotonic counter alone
- model artifact ordering explicitly
- keep stale or replayed artifacts rejectable by lineage, anchor-order, or round identity

The first practical fields for this layer are:

- `round_id`
- `round_number`
- `replaces_round_id` or equivalent lineage reference

These fields are protocol-control fields, not automatically part of the signable semantic object.

## Reviewer Obligations

Reviewers must check:

- object payload is structurally valid
- canonical hash matches recomputation
- round id is not duplicated

If `object_type = intent-v0`, reviewers must also check:

- all `intent-v0` required fields exist
- nonce format is valid
- routing / allowance slice data is coherent
- snapshot fields are coherent
- payout fields are coherent
- no obvious policy or risk conflict exists

If `object_type = seal-observation-v0`, reviewers must also check:

- all `seal-observation-v0` required fields exist
- `outpoint` matches `anchor_txid:vout`
- block fields are coherent with the same chain view
- `confirmed`, `spent`, and `spender_txid` are coherent
- `evidence_refs` are present and specific enough to audit the RGB-side claim

They are not allowed to approve on coordinator trust alone.

## Execution Modes

The side project should support four modes:

1. `fixture`
- fully local fixtures
- no real wallet or chain interaction

2. `seal-observation`
- real Bitcoin and Esplora inputs
- read-only RGB-related outpoint and evidence review
- no wallet mutation

3. `shadow-regtest`
- real Bitcoin/RGB harness inputs
- no authoritative execution from the swarm yet
- swarm validates and records the round

4. `pilot-execution`
- one node acts as the single execution owner for the relevant wallet
- reviewers still do not share write access to that same wallet state

The roadmap should reach `seal-observation` first, `shadow-regtest` next, and `pilot-execution` later.

## Audit Output

Every completed round should produce an append-only record containing:

- protocol object
- object_hash
- each review
- final decision
- commit time

That record is the swarm's real memory of decisions.
