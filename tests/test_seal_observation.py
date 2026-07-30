import json
import unittest
from pathlib import Path

from chfb_agent_swarm.seal_observation import (
    build_live_observation,
    compare_observation_to_proposal,
    hash_seal_observation_v0,
    normalize_observation,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VECTOR_DIR = PROJECT_ROOT / "test-vectors" / "seal-observation-v0"


def load_vector(filename: str) -> dict:
    return json.loads((VECTOR_DIR / filename).read_text(encoding="utf-8"))


class SealObservationVectorTests(unittest.TestCase):
    def test_chfb_anchor_001_vector_hash(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")

        self.assertEqual(
            hash_seal_observation_v0(vector["object"]),
            vector["expected_hash"],
        )

    def test_chfb_anchor_001_spent_vector_hash(self) -> None:
        vector = load_vector("chfb-anchor-001-spent.vector.json")

        self.assertEqual(
            hash_seal_observation_v0(vector["object"]),
            vector["expected_hash"],
        )

    def test_normalize_rejects_block_height_when_unconfirmed(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        invalid_object = dict(vector["object"])
        invalid_object["block_height"] = 101

        with self.assertRaisesRegex(
            ValueError,
            "block_height must be null/absent when confirmed=false",
        ):
            normalize_observation(invalid_object)

    def test_normalize_rejects_spender_txid_when_unspent(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        invalid_object = dict(vector["object"])
        invalid_object["spender_txid"] = "1" * 64

        with self.assertRaisesRegex(
            ValueError,
            "spender_txid must be null/absent when spent=false",
        ):
            normalize_observation(invalid_object)

    def test_build_live_observation_from_unconfirmed_unspent_status(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        source_object = dict(vector["object"])

        for field in (
            "confirmed",
            "block_height",
            "block_hash",
            "spent",
            "spender_txid",
            "observed_at_height",
        ):
            source_object.pop(field, None)

        original_source_object = dict(source_object)

        observation = build_live_observation(
            source_object,
            {"confirmed": False},
            {"spent": False},
            231,
        )

        self.assertFalse(observation["confirmed"])
        self.assertIsNone(observation["block_height"])
        self.assertIsNone(observation["block_hash"])
        self.assertFalse(observation["spent"])
        self.assertIsNone(observation["spender_txid"])
        self.assertEqual(observation["observed_at_height"], 231)
        self.assertEqual(source_object, original_source_object)
        self.assertNotIn("confirmed", source_object)
        self.assertNotIn("spent", source_object)
        self.assertNotIn("observed_at_height", source_object)

    def test_build_live_observation_from_confirmed_spent_status(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        source_object = dict(vector["object"])

        for field in (
            "confirmed",
            "block_height",
            "block_hash",
            "spent",
            "spender_txid",
            "observed_at_height",
        ):
            source_object.pop(field, None)

        observation = build_live_observation(
            source_object,
            {
                "confirmed": True,
                "block_height": 200,
                "block_hash": "2" * 64,
            },
            {
                "spent": True,
                "txid": "3" * 64,
            },
            231,
        )

        self.assertTrue(observation["confirmed"])
        self.assertEqual(observation["block_height"], 200)
        self.assertEqual(observation["block_hash"], "2" * 64)
        self.assertTrue(observation["spent"])
        self.assertEqual(observation["spender_txid"], "3" * 64)
        self.assertEqual(observation["observed_at_height"], 231)

    def test_compare_observation_to_proposal_accepts_matching_hash(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        observed_hash = hash_seal_observation_v0(vector["object"])
        proposal = {
            "object_hash": observed_hash,
        }

        self.assertEqual(
            compare_observation_to_proposal(proposal, observed_hash),
            [],
        )

    def test_compare_observation_to_proposal_rejects_mismatched_hash(self) -> None:
        vector = load_vector("chfb-anchor-001.vector.json")
        expected_hash = hash_seal_observation_v0(vector["object"])
        observed_hash = "4" * 64
        proposal = {
            "object_hash": expected_hash,
        }

        self.assertEqual(
            compare_observation_to_proposal(proposal, observed_hash),
            [
                {
                    "field": "observed_object_hash",
                    "expected": expected_hash,
                    "actual": observed_hash,
                    "reason_code": "hash_mismatch",
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
