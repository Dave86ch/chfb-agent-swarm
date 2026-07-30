# Contributing

CHFb Agent Swarm is a pre-alpha protocol lab. Contributions should preserve its
deterministic core and keep model reasoning outside consensus-critical code.

## Development Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -v
```

The package has no runtime dependencies outside the Python standard library.

## Change Rules

- Add or update tests for protocol behavior.
- Keep canonicalization, hashing, review, and quorum decisions deterministic.
- Treat agent prompts and transport adapters as untrusted orchestration.
- Do not commit credentials, wallet seeds, private keys, or machine-specific
  configuration.
- Do not silently change a versioned protocol object's meaning.
- Update `README.md`, `ARCHITECTURE.md`, `PROTOCOL.md`, and `ROADMAP.md` when an
  architectural change affects them.

## Artifact Rules

- Commit frozen test vectors and intentionally preserved example rounds.
- Write mutable local runs under `runtime/`; that directory is ignored.
- Never overwrite a committed historical artifact with new live data.
- Remove or replace local credentials and private infrastructure paths before
  promoting a runtime artifact into a public fixture.
- Explain whether an artifact is authoritative, derived, or test-only.

## Before Submitting

Run:

```bash
python -m unittest discover -v
python -m pip wheel . --no-deps -w dist
```

Confirm that `git status --short` contains no environment files, build outputs,
live credentials, or unrelated local artifacts.
