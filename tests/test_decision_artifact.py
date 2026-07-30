import json
import unittest
from pathlib import Path

from chfb_agent_swarm.quorum import decide_quorum

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_json(relative_path: str) -> dict:
    path = PROJECT_ROOT / relative_path
    return json.loads(path.read_text(encoding="utf-8"))


class DecisionArtifactReplayTests(unittest.TestCase):
    def test_round_002_decision_replays_from_reviews(self) -> None:
        proposal = load_json(
            "rounds/seal-observation/chfb-anchor-001.round-002.proposed.json"
        )

        review_refs = [
            "reviews/seal-observation/reviewer-response.generated.reviewer-a.json",
            "reviews/seal-observation/reviewer-response.generated.reviewer-b.json",
        ]

        reviews = [load_json(review_ref) for review_ref in review_refs]

        saved_decision = load_json(
            "decisions/seal-observation/chfb-anchor-001.round-002.decided.json"
        )

        recomputed_decision = decide_quorum(
            proposal,
            reviews,
            review_refs,
            approval_threshold=2,
            rejection_threshold=2,
        )

        self.assertEqual(recomputed_decision, saved_decision)


if __name__ == "__main__":
    unittest.main()
