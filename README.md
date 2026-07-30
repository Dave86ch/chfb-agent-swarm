# CHFb Agent Swarm

Pre-alpha research project for deterministic observation, independent agent
review, and threshold decisions around the CHFb architecture.

> This software is not production consensus or custody infrastructure. It must
> not control production funds, wallets, signing keys, or treasury authority.

## Why This Project Exists

The project explores a narrow coordination problem:

1. one coordinator proposes a deterministic protocol object
2. reviewers independently reconstruct and evaluate that object
3. a threshold rule derives the round decision from review artifacts carrying
   declared reviewer identities
4. every input and result remains replayable as an audit trail

Authority must come from independently verifiable artifacts and a declared
quorum rule, not from a central counter or an agent's natural-language claim.

## Current Capabilities

- canonical validation and tagged hashing for `seal-observation-v0`
- live, read-only Bitcoin observation through an Esplora-compatible API
- coordinator proposal generation
- independent reviewer artifact generation
- threshold decisions over an arbitrary number of distinct reviewers
- frozen positive and negative test vectors
- a complete example proposal, review, and decision round

The current implementation uses Python because the protocol is still being
specified and tested. Consensus-critical behavior is deterministic code; model
prompts and future transports remain outside that kernel.

Current reviewer identities are unauthenticated local labels. Cryptographic
identity, signatures, membership rules, replay protection, and Sybil resistance
are future protocol requirements.

## Project Boundary

- This repository is separate from `chfb-wallet`.
- The personal OpenClaw `main` instance is outside the experiment.
- The current lab topology uses three isolated nodes: one coordinator and two
  reviewers.
- The protocol is not limited to three nodes; quorum thresholds and review
  collections support larger reviewer sets.
- Nostr, HTTP, local files, and chat systems are possible transports, not the
  protocol itself.
- Wallet mutation, threshold signing, and production custody are out of scope
  for the current milestone.

The original local deployment used `second`, `third`, and `fourth` as instance
names. Public protocol documentation uses `agent-1`, `agent-2`, and `agent-3`
as portable aliases.

| Project alias | Current role |
| --- | --- |
| `agent-1` | `coordinator` |
| `agent-2` | `reviewer-a` |
| `agent-3` | `reviewer-b` |

## Quick Start

Python 3.11 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -v
```

The package has no runtime dependencies outside the Python standard library.

### Replay The Frozen Observation Hash

```bash
python scripts/hash_seal_observation.py \
  seal-observation/seal-observation/chfb-anchor-001.observed.json
```

Expected hash:

```text
f2363c884ed90f8c80721b3b633ddf76c7ffd6832ff5bee4c632c644ef5b67de
```

### Replay The Example Quorum Decision

```bash
python scripts/decide_seal_observation_round.py \
  --proposal rounds/seal-observation/chfb-anchor-001.round-002.proposed.json \
  --review reviews/seal-observation/reviewer-response.generated.reviewer-a.json \
  --review reviews/seal-observation/reviewer-response.generated.reviewer-b.json \
  --out runtime/chfb-anchor-001.round-002.decided.json \
  --approval-threshold 2 \
  --rejection-threshold 2
```

The preserved reviewers both observed a different object hash, so the resulting
decision should be `rejected` with two rejections. This example demonstrates
that the decision deriver follows reviewer evidence rather than assuming that a
coordinator proposal is correct.

## Live Regtest Use

Live observation scripts expect an Esplora-compatible API at
`http://127.0.0.1:3000` by default. The endpoint can be changed with
`--esplora-base`.

Each agent must query its own trusted chain view and create its own observation
and review artifact. Agents must not accept a coordinator-provided observation
as their independent evidence.

Write mutable local outputs under `runtime/`. That directory is ignored by Git.
Promote a run into the repository only when it has been sanitized, named as an
immutable historical artifact, and intentionally selected as a fixture.

## Frozen Regtest Artifacts

The checked-in regtest transaction IDs, contract IDs, heights, and hashes are
historical test evidence. They are not claims about the current state of any
contributor's chain.

Regtest chains are private and do not advance automatically. Another
contributor generally cannot query the original local chain, but can still
replay canonicalization, hashing, review, and quorum behavior from the frozen
artifacts.

## Artifact Classes

Authoritative protocol artifacts:

- tasks under `rounds/`
- proposals under `rounds/`
- reviewer outputs under `reviews/`
- future threshold certificates

Derived protocol artifacts:

- quorum checkpoints under `decisions/`
- deterministic reports under `reports/`
- captured observations under `seal-observation/`

Development artifacts:

- frozen vectors under `test-vectors/`
- schema and rejection examples
- mutable local outputs under ignored `runtime/`

A derived checkpoint is never sovereign truth. Any node must be able to
recompute it from the referenced authoritative artifacts.

## Documentation

- `VISION.md`: purpose and relationship to CHFb
- `ARCHITECTURE.md`: roles, boundaries, and memory model
- `PROTOCOL.md`: protocol objects and quorum flow
- `ROADMAP.md`: implementation phases
- `docs/INSTANCE_BASELINE.md`: portable local-node requirements
- `docs/REGTEST_INTEGRATION.md`: Bitcoin/RGB integration boundary
- `CONTRIBUTING.md`: development and artifact rules
- `SECURITY.md`: security scope and vulnerability reporting
- `AGENTS.md`: local agent working rules

## License

Licensed under the MIT License. See `LICENSE`.
