# Instance Baseline

## Purpose

This document records the portable requirements for the three-node development
topology. It intentionally excludes host paths, authentication material, port
numbers, and model configuration.

Instance names and deployment settings are local operator concerns, not
protocol fields.

## Development Topology

| Project alias | Original lab alias | Role |
| --- | --- | --- |
| `agent-1` | `second` | `coordinator` |
| `agent-2` | `third` | `reviewer-a` |
| `agent-3` | `fourth` | `reviewer-b` |

The original lab aliases are retained only to explain historical artifacts.
New deployments may use different instance names.

## Required Isolation

Each project node should have:

- its own configuration and workspace
- its own protocol identity
- access only to the tools required for its role
- no inherited access to a personal agent workspace
- no production wallet credentials or signing authority
- an independently selected chain-data source when testing disagreement

Local gateways should bind to loopback unless remote access is explicitly
required and separately secured.

## Role Requirements

### Coordinator

- creates a proposal from its own observation
- publishes the proposal and object hash
- does not manufacture reviewer observations or decisions
- may be selected dynamically in future rounds

### Reviewer

- reads the source target and proposal
- queries its own trusted chain view
- reconstructs and hashes its own observation
- emits an attributable approve or reject artifact
- does not mutate the coordinator's wallet or local state

### Decision Deriver

Any node may recompute the quorum decision from the same proposal, reviewer
artifacts, reviewer identities, and thresholds. The derived decision file is a
checkpoint, not a central authority.

## Private Deployment Data

Keep these values outside the repository:

- gateway tokens and API credentials
- model-provider credentials
- wallet names, seeds, and private keys
- personal filesystem paths
- externally reachable addresses
- production service configuration

Use environment variables or an ignored local configuration file when runtime
scripts eventually require these values.
