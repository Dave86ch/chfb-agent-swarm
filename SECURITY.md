# Security Policy

## Project Status

CHFb Agent Swarm is pre-alpha research software. It must not control production
funds, production wallets, signing keys, or treasury authority.

The repository currently demonstrates deterministic observation, independent
review, and threshold decision artifacts against fixture and local regtest
data. It does not claim Byzantine fault tolerance, Sybil resistance, secure
transport, authenticated reviewer identities, or production consensus.

## Reporting A Vulnerability

Do not disclose a suspected vulnerability in a public issue.

Use GitHub private vulnerability reporting when it is enabled for the
repository. If that channel is unavailable, contact the maintainer through a
private channel listed on the maintainer's GitHub profile.

Include:

- the affected file, protocol object, or workflow
- steps to reproduce the issue
- the expected and actual behavior
- the potential impact
- any suggested mitigation

Do not include active credentials, private keys, wallet seeds, or private
infrastructure details in the report.

## Supported Versions

Only the latest revision of the default branch is supported during pre-alpha
development. No compatibility or security support is promised for historical
commits, fixtures, or generated artifacts.
