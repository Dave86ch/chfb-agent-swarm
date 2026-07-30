# Vision

## Why This Exists

The CHFb documentation describes a future where governor logic evolves into autonomous agents that validate, coordinate, and eventually co-sign treasury actions. That idea is larger than the current wallet codebase and should be explored in isolation first.

This project exists to test the agent layer as its own system.

## Separation Rule

This project is separate from:

- `chfb-wallet`
- your personal OpenClaw `main` instance
- real treasury execution

That separation is intentional. It prevents personal context, production-like channels, and wallet-level concerns from polluting the experiment.

## Core Thesis

The first thing to validate is not minting. It is whether a small swarm of agents can:

1. receive a task
2. normalize it into a deterministic intent
3. validate it independently across peers
4. reach a threshold decision
5. leave an auditable trace

If that part is weak, the wallet-facing version will also be weak.

## Relationship To CHFb

This project should stay compatible with the CHFb architecture, but it should not pretend to be the full treasury system.

What it inherits from CHFb:

- deterministic intent construction
- peer validation
- threshold decision making
- auditability
- replaceable round leadership
- eventual `MintBackend` integration seam
- current governor semantics for nonce, routing, snapshot, and risk behavior
- current proposer/validator execution split driven by the single-writer RGB wallet constraint

What it explicitly defers:

- production treasury custody
- threshold Bitcoin signing
- Nostr/Blossom transport as the primary protocol
- Lightning/Taproot Assets integration

## Existing Harness We Should Use

The side project should not stay purely abstract. A real local integration harness already exists outside this folder:

- Bitcoin Core regtest
- Esplora indexer
- RGB proxy
- Alice/Bob CHFb wallet flow

That operator-managed setup is intentionally documented outside this public
repository. Its integration boundary is summarized in
`docs/REGTEST_INTEGRATION.md` and gives the swarm a realistic path to test:

1. real contract IDs and anchor outpoints
2. real spend status via Esplora
3. real invoice generation
4. real regtest mining/refresh cycles
5. later, real Alice -> Bob RGB sends

The first real integration path is not transfer execution. It is read-only seal observation against the existing Bitcoin and RGB stack.

## Observation Before Execution

The swarm should first prove that it can agree on a real RGB-related Bitcoin fact pattern:

1. which outpoint anchors a relevant RGB seal
2. whether that outpoint is confirmed or spent
3. at which chain height and block hash the observation is made
4. which RGB-side evidence artifacts are being referenced

Only after that should the project move to invoice-driven rounds and later to a single execution-owner pilot.

This is the correct bridge between the current deterministic quorum kernel and future RGB execution.

## Current Agent Direction To Track

The main project is no longer aimed at symmetric agent execution.

The agent direction now is:

1. one proposer-like node owns the real RGB wallet path for the round
2. validators independently recompute the signable object and policy checks
3. the quorum approves or rejects
4. execution state is tracked explicitly
5. proposer failure leads to deterministic re-selection inside the active signer set

The side project should reflect that direction directly, while still using softer local names:

- `coordinator` ~= proposer
- `reviewer` ~= validator

This means the side project should evolve toward:

- signable object review first
- execution-owner pilot later
- `MintBackend` integration after that

Not toward a generic peer-chat swarm.

## What This Lab Does Not Prove

Three isolated twins on one machine are enough to test:

- deterministic protocol behavior
- message flow
- auditability
- integration seams

They are not enough to prove:

- real trust-boundary separation
- Byzantine resilience
- production-grade decentralization

## Important Exclusion: Lightning

There is also a local Lightning setup, but it should not drive the first swarm roadmap.

Reason:

- the current CHFb governor seam is RGB-based
- the documented Lightning setup is centered on Lightning Terminal / Taproot Assets infrastructure
- that is a separate integration track and would blur the swarm's purpose too early

So for this project:

- Bitcoin regtest + RGB harness: yes, early
- Lightning/Taproot Assets path: later, separate research track

## Naming Decision

The CHFb docs use `proposer/validator`.

For this project, the preferred terms are:

- `coordinator`
- `reviewer`

Reason: in this phase, the lead agent should be understood as a temporary round coordinator, not as the authority. Authority should emerge from the threshold decision.

## Success Condition

This project is successful when three isolated agents can perform a repeatable local quorum workflow with:

- deterministic inputs
- independent review
- threshold acceptance or rejection
- persistent shared audit output

That is the minimum believable prototype for the agent layer.

The current lab now has the required three project nodes; what remains is making them cooperate through a deterministic protocol.
