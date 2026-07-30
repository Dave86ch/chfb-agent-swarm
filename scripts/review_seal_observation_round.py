import argparse
import json
from pathlib import Path
from typing import Any

from chfb_agent_swarm.esplora import fetch_json, fetch_text
from chfb_agent_swarm.seal_observation import (
    build_live_observation,
    compare_observation_to_proposal,
    hash_seal_observation_v0,
    normalize_observation,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="review_seal_observation_round.py",
        description="Build a live seal-observation round.reviewed artifact.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--proposal", required=True, help="Path to round.proposed JSON."
    )
    parser.add_argument(
        "--source", required=True, help="Path to the source fixture JSON."
    )
    parser.add_argument("--reviewer-id", required=True, help="Reviewer protocol id.")
    parser.add_argument(
        "--reviewer-instance", required=True, help="Reviewer instance id."
    )
    parser.add_argument(
        "--observed-out",
        required=True,
        help="Output path for reviewer observation JSON.",
    )
    parser.add_argument(
        "--review-out", required=True, help="Output path for round.reviewed JSON."
    )
    parser.add_argument(
        "--esplora-base",
        default="http://127.0.0.1:3000",
        help="Local Esplora base URL.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=5.0,
        help="HTTP timeout for Esplora requests.",
    )
    return parser


def load_json(path: Path) -> dict[str, Any]:
    """Read a JSON artifact from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write a JSON artifact with stable formatting."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def build_review(
    proposal: dict[str, Any],
    reviewer_id: str,
    reviewer_instance: str,
    observed_hash: str,
    tip_height: int,
    mismatches: list[dict[str, Any]],
) -> dict[str, Any]:
    decision = "approve" if not mismatches else "reject"

    return {
        "round_id": proposal["round_id"],
        "reviewer_id": reviewer_id,
        "reviewer_instance": reviewer_instance,
        "object_type": proposal["object_type"],
        "object_hash": observed_hash,
        "observed_tip_height": tip_height,
        "decision": decision,
        "decision_code": (
            "object_hash_match" if decision == "approve" else "object_hash_mismatch"
        ),
        "mismatches": mismatches,
        "status": "final",
    }


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    proposal_path = Path(args.proposal).resolve()
    source_path = Path(args.source).resolve()
    observed_output = Path(args.observed_out).resolve()
    review_output = Path(args.review_out).resolve()

    proposal = load_json(proposal_path)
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

    observation = normalize_observation(
        build_live_observation(source_obj, tx_status, outspend_status, tip_height)
    )
    observed_hash = hash_seal_observation_v0(observation)
    mismatches = compare_observation_to_proposal(proposal, observed_hash)

    review = build_review(
        proposal,
        args.reviewer_id,
        args.reviewer_instance,
        observed_hash,
        tip_height,
        mismatches,
    )

    write_json(observed_output, observation)
    write_json(review_output, review)

    print(review_output)


if __name__ == "__main__":
    main()
