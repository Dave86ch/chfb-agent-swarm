import argparse
import json
from pathlib import Path

from chfb_agent_swarm.quorum import decide_quorum


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="decide_seal_observation_round.py",
        description="Derive a round.decided artifact from review artifacts.",
        allow_abbrev=False,
    )
    parser.add_argument("--proposal", required=True)
    parser.add_argument("--review", action="append", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--approval-threshold", type=int, required=True)
    parser.add_argument("--rejection-threshold", type=int, required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()

    proposal = load_json(Path(args.proposal))
    review_paths = [Path(path) for path in args.review]
    reviews = [load_json(path) for path in review_paths]

    decision = decide_quorum(
        proposal,
        reviews,
        [str(path) for path in review_paths],
        approval_threshold=args.approval_threshold,
        rejection_threshold=args.rejection_threshold,
    )

    write_json(Path(args.out), decision)
    print(args.out)


if __name__ == "__main__":
    main()
