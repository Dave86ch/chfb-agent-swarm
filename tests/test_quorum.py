import unittest

from chfb_agent_swarm.quorum import decide_quorum


class QuorumDecisionTests(unittest.TestCase):
    def test_two_rejects_reject_round(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
                "mismatches": [{"reason_code": "hash_mismatch"}],
            },
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-b",
                "object_type": "seal-observation-v0",
                "decision": "reject",
                "mismatches": [{"reason_code": "hash_mismatch"}],
            },
        ]

        decision = decide_quorum(
            proposal,
            reviews,
            [
                "reviews/seal-observation/reviewer-response.generated.reviewer-a.json",
                "reviews/seal-observation/reviewer-response.generated.reviewer-b.json",
            ],
            approval_threshold=2,
            rejection_threshold=2,
        )

        self.assertEqual(decision["result"], "rejected")
        self.assertEqual(decision["result_code"], "threshold_reject")
        self.assertEqual(decision["support_count"], 0)
        self.assertEqual(decision["reject_count"], 2)
        self.assertEqual(len(decision["mismatch_summary"]), 2)

    def test_two_approvals_accept_round(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "approve",
            },
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-b",
                "object_type": "seal-observation-v0",
                "decision": "approve",
            },
        ]

        decision = decide_quorum(
            proposal,
            reviews,
            ["review-a.json", "review-b.json"],
            approval_threshold=2,
            rejection_threshold=2,
        )

        self.assertEqual(decision["result"], "accepted")
        self.assertEqual(decision["result_code"], "threshold_approve")
        self.assertEqual(decision["support_count"], 2)
        self.assertEqual(decision["reject_count"], 0)
        self.assertEqual(decision["mismatch_summary"], [])

    def test_duplicate_reviewer_id_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
        ]

        with self.assertRaisesRegex(ValueError, "duplicate reviewer_id"):
            decide_quorum(
                proposal,
                reviews,
                ["review-a.json", "review-a-copy.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_blank_reviewer_id_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "   ",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "reviewer_id must be a non-empty string",
        ):
            decide_quorum(
                proposal,
                reviews,
                ["review-a.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_non_string_reviewer_id_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": 123,
                "object_type": "seal-observation-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "reviewer_id must be a non-empty string",
        ):
            decide_quorum(
                proposal,
                reviews,
                ["review-a.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_review_from_wrong_round_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/999",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(ValueError, "review round_id mismatch"):
            decide_quorum(
                proposal,
                reviews,
                ["wrong-round-review.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_review_with_wrong_object_type_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "intent-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(ValueError, "review object_type mismatch"):
            decide_quorum(
                proposal,
                reviews,
                ["wrong-object-type-review.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_review_refs_length_mismatch_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-b",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
        ]

        with self.assertRaisesRegex(ValueError, "review_refs length mismatch"):
            decide_quorum(
                proposal,
                reviews,
                ["only-one-review-ref.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_duplicate_review_ref_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-b",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            },
        ]

        with self.assertRaisesRegex(ValueError, "duplicate review_ref"):
            decide_quorum(
                proposal,
                reviews,
                ["review-a.json", "review-a.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_zero_approval_threshold_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        with self.assertRaisesRegex(ValueError, "approval_threshold must be >= 1"):
            decide_quorum(
                proposal,
                [],
                [],
                approval_threshold=0,
                rejection_threshold=2,
            )

    def test_zero_rejection_threshold_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        with self.assertRaisesRegex(ValueError, "rejection_threshold must be >= 1"):
            decide_quorum(
                proposal,
                [],
                [],
                approval_threshold=2,
                rejection_threshold=0,
            )

    def test_blank_review_ref_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "review_ref must be a non-empty string",
        ):
            decide_quorum(
                proposal,
                reviews,
                ["   "],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_non_string_review_ref_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "reject",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "review_ref must be a non-empty string",
        ):
            decide_quorum(
                proposal,
                reviews,
                [123],
                approval_threshold=2,
                rejection_threshold=2,
            )

    def test_unknown_review_decision_is_rejected(self) -> None:
        proposal = {
            "round_id": "seal-observation/chfb-anchor-001/002",
            "object_type": "seal-observation-v0",
            "object_hash": "a" * 64,
        }

        reviews = [
            {
                "round_id": "seal-observation/chfb-anchor-001/002",
                "reviewer_id": "reviewer-a",
                "object_type": "seal-observation-v0",
                "decision": "maybe",
            }
        ]

        with self.assertRaisesRegex(ValueError, "unknown review decision"):
            decide_quorum(
                proposal,
                reviews,
                ["review-a.json"],
                approval_threshold=2,
                rejection_threshold=2,
            )

if __name__ == "__main__":
    unittest.main()
