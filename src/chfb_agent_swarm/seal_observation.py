"""Shared seal-observation helpers for coordinator and reviewer scripts."""

import hashlib
import re
from typing import Any

__all__ = [
    "TAG",
    "build_live_observation",
    "normalize_observation",
    "canonical_payload",
    "hash_seal_observation_v0",
    "compare_observation_to_proposal",
]

TAG = "chfb-agent-swarm/seal-observation-v0"
NETWORKS = {"bitcoin", "mainnet", "testnet", "signet", "regtest"}
HEX_64_RE = re.compile(r"^[0-9a-f]{64}$")


def build_live_observation(
    source_obj: dict[str, Any],
    tx_status: dict[str, Any],
    outspend_status: dict[str, Any],
    tip_height: int,
) -> dict[str, Any]:
    """Merge the stable fixture with current Bitcoin-side state."""
    observation = dict(source_obj)

    confirmed = bool(tx_status["confirmed"])
    spent = bool(outspend_status["spent"])

    observation["confirmed"] = confirmed
    observation["block_height"] = tx_status.get("block_height") if confirmed else None
    observation["block_hash"] = tx_status.get("block_hash") if confirmed else None
    observation["spent"] = spent
    observation["spender_txid"] = outspend_status.get("txid") if spent else None
    observation["observed_at_height"] = tip_height

    return observation


def fail(msg: str) -> None:
    raise ValueError(msg)


def require_non_negative_int(value: Any, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        fail(f"{field_name} must be a non-negative integer, got {value!r}")
    return value


def require_bool(value: Any, field_name: str) -> bool:
    if not isinstance(value, bool):
        fail(f"{field_name} must be a bool, got {value!r}")
    return value


def require_non_empty_string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{field_name} must be a non-empty string, got {value!r}")
    return value.strip()


def require_hex_64(value: Any, field_name: str) -> str:
    text = require_non_empty_string(value, field_name).lower()
    if not HEX_64_RE.fullmatch(text):
        fail(f"{field_name} must be a 64-char lowercase hex string, got {value!r}")
    return text


def u64_be(value: int) -> bytes:
    return require_non_negative_int(value, "integer").to_bytes(8, "big")


def bool_byte(value: bool) -> bytes:
    return b"\x01" if require_bool(value, "boolean") else b"\x00"


def str_bytes(value: str) -> bytes:
    return value.encode("utf-8")


def frame(name: str, value_bytes: bytes) -> bytes:
    name_bytes = name.encode("utf-8")
    return (
        len(name_bytes).to_bytes(8, "big")
        + name_bytes
        + len(value_bytes).to_bytes(8, "big")
        + value_bytes
    )


def normalize_observation(obs: dict[str, Any]) -> dict[str, Any]:
    if obs.get("object_type") != "seal-observation-v0":
        fail("object_type must be seal-observation-v0")

    network = require_non_empty_string(obs.get("network"), "network")
    if network not in NETWORKS:
        fail(f"network must be one of {sorted(NETWORKS)}, got {network!r}")

    contract_id = require_non_empty_string(obs.get("contract_id"), "contract_id")
    anchor_txid = require_hex_64(obs.get("anchor_txid"), "anchor_txid")
    vout = require_non_negative_int(obs.get("vout"), "vout")
    outpoint = require_non_empty_string(obs.get("outpoint"), "outpoint")
    confirmed = require_bool(obs.get("confirmed"), "confirmed")
    spent = require_bool(obs.get("spent"), "spent")
    observed_at_height = require_non_negative_int(
        obs.get("observed_at_height"),
        "observed_at_height",
    )

    expected_outpoint = f"{anchor_txid}:{vout}"
    if outpoint != expected_outpoint:
        fail(f"outpoint mismatch: expected {expected_outpoint}, got {outpoint}")

    if confirmed:
        block_height = require_non_negative_int(obs.get("block_height"), "block_height")
        block_hash = require_hex_64(obs.get("block_hash"), "block_hash")
        if observed_at_height < block_height:
            fail(
                "observed_at_height must be >= block_height when confirmed=true, "
                f"got observed_at_height={observed_at_height}, block_height={block_height}"
            )
    else:
        if obs.get("block_height") is not None:
            fail("block_height must be null/absent when confirmed=false")
        if obs.get("block_hash") is not None:
            fail("block_hash must be null/absent when confirmed=false")
        block_height = None
        block_hash = None

    if spent:
        spender_txid = require_hex_64(obs.get("spender_txid"), "spender_txid")
    else:
        if obs.get("spender_txid") is not None:
            fail("spender_txid must be null/absent when spent=false")
        spender_txid = None

    wallet_ref = obs.get("wallet_ref")
    if wallet_ref is not None:
        require_non_empty_string(wallet_ref, "wallet_ref")

    evidence_refs = obs.get("evidence_refs")
    if evidence_refs is not None:
        if not isinstance(evidence_refs, list) or not all(
            isinstance(entry, str) and entry.strip() for entry in evidence_refs
        ):
            fail("evidence_refs must be a list of non-empty strings")

    return {
        "object_type": "seal-observation-v0",
        "network": network,
        "contract_id": contract_id,
        "anchor_txid": anchor_txid,
        "vout": vout,
        "outpoint": outpoint,
        "confirmed": confirmed,
        "block_height": block_height,
        "block_hash": block_hash,
        "spent": spent,
        "spender_txid": spender_txid,
        "wallet_ref": wallet_ref,
        "evidence_refs": evidence_refs,
        "observed_at_height": observed_at_height,
    }


def canonical_payload(obs: dict[str, Any]) -> bytes:
    normalized = normalize_observation(obs)
    parts = [
        frame("network", str_bytes(normalized["network"])),
        frame("contract_id", str_bytes(normalized["contract_id"])),
        frame("anchor_txid", str_bytes(normalized["anchor_txid"])),
        frame("vout", u64_be(normalized["vout"])),
        frame("confirmed", bool_byte(normalized["confirmed"])),
        frame(
            "block_height",
            u64_be(normalized["block_height"]) if normalized["confirmed"] else b"",
        ),
        frame(
            "block_hash",
            str_bytes(normalized["block_hash"]) if normalized["confirmed"] else b"",
        ),
        frame("spent", bool_byte(normalized["spent"])),
        frame(
            "spender_txid",
            str_bytes(normalized["spender_txid"]) if normalized["spent"] else b"",
        ),
        frame("observed_at_height", u64_be(normalized["observed_at_height"])),
    ]
    return b"".join(parts)


def tagged_hash(tag: str, payload: bytes) -> str:
    tag_hash = hashlib.sha256(tag.encode("utf-8")).digest()
    return hashlib.sha256(tag_hash + tag_hash + payload).hexdigest()


def compare_observation_to_proposal(
    proposal: dict[str, Any],
    observed_object_hash: str,
) -> list[dict[str, Any]]:
    """Compare a reviewer-local observation hash against a coordinator proposal."""
    expected_hash = require_hex_64(proposal.get("object_hash"), "proposal.object_hash")
    actual_hash = require_hex_64(observed_object_hash, "observed_object_hash")

    if actual_hash == expected_hash:
        return []

    return [
        {
            "field": "observed_object_hash",
            "expected": expected_hash,
            "actual": actual_hash,
            "reason_code": "hash_mismatch",
        }
    ]


def hash_seal_observation_v0(obs: dict[str, Any]) -> str:
    return tagged_hash(TAG, canonical_payload(obs))
