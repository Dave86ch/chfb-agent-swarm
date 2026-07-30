#!/usr/bin/env python3

"""Create a live round.proposed artifact for a seal-observation round.

This script is meant to be run by the coordinator instance. It turns a stable
source fixture plus live Bitcoin-side status into:

- one live observed object for the coordinator
- one round.proposed artifact that other reviewers can evaluate independently

It intentionally keeps the protocol meaning narrow:
- read the stable target identity from the fixture
- fetch live chain status from local Esplora
- normalize and hash the resulting observation with the shared protocol hasher
- emit the coordinator's proposal using the schema documented in PROTOCOL.md
"""

import argparse
import json
from pathlib import Path
from typing import Any

from chfb_agent_swarm.esplora import fetch_json, fetch_text
from chfb_agent_swarm.seal_observation import (
    build_live_observation,
    hash_seal_observation_v0,
    normalize_observation,
)


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser for the coordinator runtime script."""
    parser = argparse.ArgumentParser(
        prog="propose_seal_observation_round.py",
        description="Build a live seal-observation round.proposed artifact.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--source",
        required=True,
        help="Path to the static seal-observation source fixture JSON.",
    )
    parser.add_argument(
        "--round-id",
        required=True,
        help="Round identifier, for example seal-observation/chfb-anchor-001/002.",
    )
    parser.add_argument(
        "--coordinator-id",
        required=True,
        help="Coordinator instance id, for example agent-1.",
    )
    parser.add_argument(
        "--observed-out",
        required=True,
        help="Output path for the coordinator's observed JSON.",
    )
    parser.add_argument(
        "--proposal-out",
        required=True,
        help="Output path for the round.proposed JSON.",
    )
    parser.add_argument(
        "--esplora-base",
        default="http://127.0.0.1:3000",
        help="Base URL for the local Esplora HTTP API.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=5.0,
        help="HTTP timeout for local Esplora requests.",
    )
    return parser


def load_json(path: Path) -> dict[str, Any]:
    """Read a JSON file from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def build_proposal(
    round_id: str,
    coordinator_id: str,
    observation: dict[str, Any],
    object_hash: str,
) -> dict[str, Any]:
    """Build the narrow round.proposed artifact from the live observation."""
    return {
        "round_id": round_id,
        "object_type": observation["object_type"],
        "object": observation,
        "object_hash": object_hash,
        "coordinator_id": coordinator_id,
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON with stable indentation and a trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    source_path = Path(args.source).resolve()
    observed_output = Path(args.observed_out).resolve()
    proposal_output = Path(args.proposal_out).resolve()

    source_obj = load_json(source_path)
    txid = source_obj["anchor_txid"]
    vout = source_obj["vout"]

    tx_status = fetch_json(
        f"{args.esplora_base}/tx/{txid}/status",
        args.timeout_seconds,
        "tx status",
    )
    outspend_status = fetch_json(
        f"{args.esplora_base}/tx/{txid}/outspend/{vout}",
        args.timeout_seconds,
        "outspend status",
    )
    tip_height = int(
        fetch_text(
            f"{args.esplora_base}/blocks/tip/height",
            args.timeout_seconds,
            "tip height",
        )
    )

    # Normalize before emitting so the proposal carries the exact object shape
    # enforced by the shared protocol hasher.
    observation = normalize_observation(
        build_live_observation(source_obj, tx_status, outspend_status, tip_height)
    )
    object_hash = hash_seal_observation_v0(observation)
    proposal = build_proposal(args.round_id, args.coordinator_id, observation, object_hash)

    write_json(observed_output, observation)
    write_json(proposal_output, proposal)

    print(proposal_output)


if __name__ == "__main__":
    main()
