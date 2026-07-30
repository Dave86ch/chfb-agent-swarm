# AGENTS.md

## Scope

This project is a separate agent-swarm lab. It is not the `chfb-wallet` repository and it is not the personal OpenClaw `main` instance.

## Hard Boundaries

- Do not modify `chfb-wallet` unless explicitly instructed
- Do not modify `~/.openclaw` unless explicitly instructed
- Do not modify `~/.openclaw-second`, `~/.openclaw-third`, or any future project instance unless explicitly instructed
- You may read those instance directories to collect factual configuration information

## Working Goal

Build and document the agent coordination layer first:

- deterministic CHFb-compatible intent creation
- independent peer review
- threshold decision
- persistent audit trail
- professional implementation quality grounded in current local docs and primary online documentation

Do not skip ahead to wallet authority or transport-specific debugging unless explicitly requested.

## Coupling Rule

The side project must stay coupled to the current CHFb governor seam.

Preferred order of truth:

1. current `chfb-governor` code semantics
2. current CHFb roadmap documents
3. this side project's abstractions

Do not invent a generic protocol if CHFb already defines a narrower deterministic behavior.

## Research Rule

For every new implementation step:

1. re-check the relevant local CHFb and side-project documentation
2. re-check current primary online documentation for the involved technology
3. prefer official docs, primary specs, and maintainer sources over summaries
4. compare the planned step against current best practices before implementing it

The project should stay technically current and defensible, not just internally consistent.

## Preferred Language

Within this project, prefer:

- `coordinator`
- `reviewer`
- `quorum decision`

Use `proposer/validator` only when mapping this lab to the CHFb roadmap.

## Documentation Rule

When the architecture changes, update the docs in this folder first:

- `README.md`
- `VISION.md`
- `ARCHITECTURE.md`
- `PROTOCOL.md`
- `ROADMAP.md`

Keep the project boundary explicit.

## Transport Rule

Prefer local deterministic transport for early work:

- local files
- local HTTP
- append-only event logs

Treat Nostr, Telegram, and similar channels as adapters, not as the core protocol.

## Real Integration Rule

The local Bitcoin/RGB harness is a valid early integration target.

Use it in this order:

1. fixture rounds
2. `seal-observation` rounds
3. `shadow-regtest` rounds
4. single-executor pilot rounds

Respect the single-writer wallet rule from the CHFb security docs. Reviewers should not concurrently mutate the same RGB wallet state.

## Teaching and Collaboration Format

When working in guided implementation mode:

- explain before showing code
- keep scope to one micro-step unless a broader batch is explicitly requested
- use this response order:
  1. concept first
  2. reason for the change now
  3. walkthrough of the code or protocol flow
  4. minimal code or command snippet
  5. expected result / verification

The goal is not only to move the code forward, but to make the system design understandable to another agent or human reviewer.
