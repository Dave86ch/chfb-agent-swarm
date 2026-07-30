# Architecture

## System Boundary

This project is an agent coordination lab.

It is not:

- the CHFb wallet
- the governor HTTP service
- the treasury execution layer

It is the layer that should eventually sit between incoming requests and any real execution backend.

## Instance Layout

### Excluded

- `main`: personal agent, outside this project

### Included

- `agent-1`: project alias for OpenClaw instance `second`
- `agent-2`: project alias for OpenClaw instance `third`
- `agent-3`: project alias for OpenClaw instance `fourth`

## Current Baseline

The current project nodes are configured as isolated local OpenClaw instances with:

- separate workspaces
- separate memory stores
- `openai-codex/gpt-5.3-codex` as primary model
- local memory search enabled
- `web_fetch` enabled
- `web_search` disabled
- no Telegram, WhatsApp, or Nostr plugins enabled
- no channel accounts configured

See `docs/INSTANCE_BASELINE.md` for the factual snapshot.
See `docs/REGTEST_INTEGRATION.md` for the real local CHFb harness this project should target.

Important caveat:

- the three current project nodes run on the same machine and same operator boundary
- this is good for protocol experimentation
- it is not evidence of real adversarial decentralization or fault isolation

Current intended role mapping:

| Project alias | OpenClaw instance | Role |
| --- | --- | --- |
| `agent-1` | `second` | `coordinator` |
| `agent-2` | `third` | `reviewer-a` |
| `agent-3` | `fourth` | `reviewer-b` |

The aliases are stable project names. They do not rename or mutate the actual
OpenClaw instance directories.

## Role Model

The target swarm role model is:

- `coordinator`
- `reviewer-a`
- `reviewer-b`

The coordinator:

- receives the incoming task
- receives the incoming seal-observation request when the round is read-only
- normalizes it into canonical intent fields
- assembles canonical seal-observation fields when the round is chain-observation
- computes the intent hash
- computes the observation hash
- distributes the proposal to peers
- aggregates peer responses
- records the threshold decision
- later, becomes the single execution-owner for the relevant wallet path in execution rounds

The reviewers:

- reconstruct the intent independently
- reconstruct the seal observation independently
- verify deterministic fields and policy rules
- verify chain facts and RGB evidence references
- emit approval or rejection with reasons
- later, validate execution artifacts without sharing wallet write access

## Integration Boundary With CHFb

This side project should couple to CHFb at the deterministic governor seam, not at the transport or wallet UX layer.

That means the swarm should converge on:

- current `compute_intent_hash` semantics from `chfb-governor`
- current nonce/idempotency semantics
- current routing semantics
- current risk-gate semantics
- current proposer/validator execution model
- current execution-ledger direction
- later, the `MintBackend` execution seam

It should not initially couple to:

- Nostr DM behavior
- Telegram bot behavior
- generic LLM conversation state
- Lightning/Taproot Assets infrastructure

## Observation Layer Before Execution

The first real Bitcoin/RGB integration layer should be read-only.

That layer has two data classes:

- Bitcoin chain facts from Bitcoin Core and Esplora
- RGB evidence references from wallet or contract-side artifacts

Important constraint:

- Esplora can prove Bitcoin-side outpoint facts
- Esplora cannot prove RGB ownership or full RGB state by itself

So the swarm must keep those concerns separate:

- `seal-observation-v0` records the Bitcoin anchor facts
- `evidence_refs` point to the RGB-side artifacts being relied on

## Execution Owner Boundary

Real RGB wallet mutation belongs to one node only.

So the architecture should distinguish:

- `observer` behavior: read-only chain and artifact inspection
- `execution-owner` behavior: the single node allowed to mutate the relevant RGB wallet state

In early phases, the swarm should implement observer behavior first and execution-owner behavior later.

## Deterministic Round Leadership

The side project should track the main project’s current direction on round leadership:

- one leader for the round
- deterministic re-selection if that leader stalls
- stale round artifacts rejected by round identity and ordering rules

So the protocol should evolve toward:

- active signer set
- `round_number`
- deterministic leader selection or re-selection
- explicit rejection of stale proposals

## Why Not Call It "Proposer" Here

The final CHFb roadmap does use a proposer/validator split. That makes sense once there is a real execution package to build.

For this lab, `coordinator` is the safer term because:

- it reduces the risk of treating one agent like the real decision-maker
- it emphasizes round leadership, not authority
- it keeps the project honest about what is being tested

Mapping:

- `coordinator` ~= roadmap `proposer`
- `reviewer` ~= roadmap `validator`

## Decision Authority

The coordinator is not the authority.

Decision authority is the threshold rule:

- target default: `2-of-3`

The system's will is the quorum result, not the coordinator output.

Any `round.decided` artifact written by the coordinator is only a derived
checkpoint. It is valid only if any node can recompute the same result from the
referenced review artifacts and the active quorum rule.

## Single-Writer Wallet Rule

The local CHFb security docs explicitly require single-writer discipline for wallets.

For the swarm this implies:

- reviewers must not share concurrent write access to the same RGB wallet state
- if a real RGB execution step is tested, only one node should act as the execution owner for that wallet
- reviewers should validate inputs and artifacts, not mutate the same wallet database

This is a hard architectural constraint, not a convenience preference.

## Same-Host Limitation

Because the current swarm runs on one host:

- common-mode failures remain possible
- one host compromise can affect all three nodes
- one runtime bug can affect all three nodes

So this lab should be interpreted as:

- a protocol-validity environment
- not a production security model

## Memory Model

This project should keep 3 memory layers:

1. Local agent memory
- each instance keeps its own working/session memory

2. Shared protocol memory
- a common journal of intents, reviews, and decisions

3. Distilled project memory
- durable design decisions, invariants, and lessons learned

The shared protocol journal matters more than shared chat history. The project should optimize for replayable decision traces, not conversational continuity alone.

## Transport Rule

Start with local transport.

Preferred early transport options:

- local files
- local HTTP
- local queue or append-only event log

Do not treat Nostr or Telegram as the protocol at this stage. They are possible future transports, not the core coordination mechanism.
