# Regtest Integration

## Purpose

This document defines how the side project should use the existing local CHFb Bitcoin/RGB setup.

It is not a complete infrastructure setup guide. Each operator supplies and
secures their own local harness.

## Existing Local Harness

The local CHFb environment already documents:

- Bitcoin Core regtest
- Esplora
- RGB proxy
- Alice/Bob wallet workflow

The original operator setup and security documents are intentionally not part
of this public repository. The protocol-facing rules needed by contributors are
recorded here and in `SECURITY.md`.

Key existing flow from the local docs:

1. fund Bob with BTC
2. create Bob allocation UTXOs
3. create Bob invoice
4. send CHFb from Alice
5. mine and refresh both wallets

## Why This Matters

This harness gives the swarm real artifacts to reason about:

- real contract IDs
- real blinded invoices
- real regtest block heights
- real refresh cycles
- real Alice -> Bob wallet state transitions

That makes it the correct first integration target after local fixture rounds.

## Observation Before Transfer

The first real swarm/harness test should be read-only.

Start from an already-known RGB anchor or wallet artifact, then have the swarm agree on:

- the anchor outpoint
- the current Bitcoin-side status of that outpoint
- the chain height and block context used for observation
- the RGB-side evidence references tied to that observation

This is a better first integration step than immediately running invoice/send flows, because it uses the real stack without violating the single-writer constraint.

## Hard Constraint: Single-Writer Wallet Rule

The local CHFb security docs say the same wallet must not be used by multiple writers concurrently.

Implication for the swarm:

- reviewers must not share write access to the same RGB wallet
- if the swarm performs a real RGB action, only one node may own that execution path for that wallet
- reviewers should validate inputs and outputs, not mutate the same wallet database

## Recommended Integration Modes

### 1. Fixture Mode

- no real chain or wallet access required
- all inputs come from local files

### 2. Seal Observation Mode

- use the real local harness for Bitcoin-side observation
- query real outpoints and spend status
- reference real RGB-side evidence artifacts
- no wallet mutation

### 3. Shadow Regtest Mode

- use the real local harness for inputs
- swarm derives and reviews intent
- swarm records the full round
- actual wallet execution remains outside swarm authority

### 4. Pilot Execution Mode

- one designated swarm node acts as execution owner
- that node performs a real Alice -> Bob RGB operation
- reviewers validate the proposed round and resulting artifacts

## First Real Integration Target

The first real swarm/harness test should be:

1. obtain a real CHFb contract id and anchor outpoint from the local setup
2. query Bitcoin-side status from the local chain and Esplora view
3. gather explicit RGB-side evidence references
4. coordinator constructs `seal-observation-v0`
5. both reviewers recompute and validate it
6. swarm records accepted or rejected observation round

Frozen completed reference:

- `seal-observation/seal-observation/chfb-anchor-001.observed.json`
- `test-vectors/seal-observation-v0/chfb-anchor-001.vector.json`

These files preserve a historical observation at height `101`. They are
deterministic test evidence, not a statement about the current height or state
of any live regtest chain.

The next real swarm/harness test should be:

1. obtain a Bob invoice from the existing local setup
2. gather the CHFb claim-relevant fields
3. coordinator constructs `intent-v0`
4. both reviewers recompute and validate it
5. swarm records accepted or rejected round
6. optionally run the actual RGB send only through one designated execution node
7. mine and refresh
8. compare the swarm log with actual wallet outcome

## Important Exclusion: Lightning

There is also a local Lightning setup, but it is not the first integration path for this project.

Reason:

- the current CHFb governor seam is RGB-based
- the local Lightning documentation is centered on Lightning Terminal / Taproot Assets infrastructure
- that is not the same thing as the current CHFb RGB claim-intent path

So:

- local RGB regtest harness: in scope early
- Lightning / Taproot Assets path: separate later research track
