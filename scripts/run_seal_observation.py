#!/usr/bin/env python3

"""Build a live seal-observation artifact and evaluate it against a task.

This script keeps the volatile parts of the workflow in deterministic code:
- reading the task and fixture files
- querying local Esplora
- building the live observation object
- hashing it with the shared protocol hasher
- computing machine-readable mismatches

The agent can later consume the output of this script instead of doing raw
network queries and ad hoc reasoning inside a prompt.
"""

import json
import sys
from pathlib import Path
from typing import Any

from chfb_agent_swarm.esplora import fetch_json, fetch_text
from chfb_agent_swarm.seal_observation import (
    build_live_observation,
    hash_seal_observation_v0,
)


def load_json(path: Path) -> dict[str, Any]:
    """Read a JSON file from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def compare_against_task(
    task: dict[str, Any],
    vector: dict[str, Any],
    obs: dict[str, Any],
    obs_hash: str,
) -> list[dict[str, Any]]:
    """Build deterministic mismatches between the live observation and the task.

    This function does not ask the model to decide anything. It turns the task's
    acceptance rule into explicit comparisons that later agents can review.
    """
    mismatches: list[dict[str, Any]] = []

    acceptance = task["acceptance_rule"]
    expected_tip = acceptance["tip_height_must_equal"]
    expected_hash = acceptance["hash_must_equal"]
    vector_obj = vector["object"]

    if obs["observed_at_height"] != expected_tip:
        mismatches.append(
            {
                "field": "observed_tip_height",
                "expected": expected_tip,
                "actual": obs["observed_at_height"],
                "reason_code": "tip_height_mismatch",
            }
        )

    if obs_hash != expected_hash:
        mismatches.append(
            {
                "field": "observed_object_hash",
                "expected": expected_hash,
                "actual": obs_hash,
                "reason_code": "hash_mismatch",
            }
        )

    # Compare only the fields the task says are required for this round.
    for field in task["required_fields"]:
        if vector_obj.get(field) != obs.get(field):
            mismatches.append(
                {
                    "field": field,
                    "expected": vector_obj.get(field),
                    "actual": obs.get(field),
                    "reason_code": "object_mismatch",
                }
            )

    return mismatches


def main() -> None:
    """CLI entry point.

    Arguments:
    1. task path
    2. output path for the live observed object
    3. output path for the report derived from that observation
    """
    if len(sys.argv) != 4:
        print(
            "usage: run_seal_observation.py <task.json> <observed_output.json> <report_output.json>",
            file=sys.stderr,
        )
        sys.exit(1)

    task_path = Path(sys.argv[1]).resolve()
    observed_output = Path(sys.argv[2]).resolve()
    report_output = Path(sys.argv[3]).resolve()

    # The task lives under chfb-agent-swarm/rounds/seal-observation/.
    # parents[2] walks back to the project root: chfb-agent-swarm/.
    repo_root = task_path.parents[2]

    task = load_json(task_path)
    source_path = repo_root / task["source_ref"]
    vector_path = repo_root / task["vector_ref"]

    source_obj = load_json(source_path)
    vector = load_json(vector_path)

    target = task["target"]
    txid = target["anchor_txid"]
    vout = target["vout"]

    esplora_base = task["chain_sources"]["esplora_base"]

    status = fetch_json(f"{esplora_base}/tx/{txid}/status", 5.0, "tx status")
    outspend = fetch_json(
        f"{esplora_base}/tx/{txid}/outspend/{vout}",
        5.0,
        "outspend status",
    )
    tip_height = int(fetch_text(f"{esplora_base}/blocks/tip/height", 5.0, "tip height"))

    obs = build_live_observation(source_obj, status, outspend, tip_height)
    obs_hash = hash_seal_observation_v0(obs)
    mismatches = compare_against_task(task, vector, obs, obs_hash)

    report = {
        "round_id": task["round_id"],
        "object_type": task["object_type"],
        "task_ref": str(task_path.relative_to(repo_root)),
        "source_ref": task["source_ref"],
        "vector_ref": task["vector_ref"],
        "observed_object_ref": str(observed_output.relative_to(repo_root)),
        "observed_tip_height": obs["observed_at_height"],
        "observed_object_hash": obs_hash,
        "recommended_decision": "approve" if not mismatches else "reject",
        "status": "matched" if not mismatches else "stale_or_mismatched",
        "mismatches": mismatches,
    }

    observed_output.parent.mkdir(parents=True, exist_ok=True)
    report_output.parent.mkdir(parents=True, exist_ok=True)

    observed_output.write_text(json.dumps(obs, indent=2) + "\n", encoding="utf-8")
    report_output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Print the report path so the caller can immediately inspect the result.
    print(report_output)


if __name__ == "__main__":
    main()
