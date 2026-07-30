from typing import Any


def decide_quorum(
    proposal: dict[str, Any],
    reviews: list[dict[str, Any]],
    review_refs: list[str],
    approval_threshold: int,
    rejection_threshold: int,
) -> dict[str, Any]:
    """Derive a round.decided checkpoint from reviewer artifacts."""

    support_count = 0
    reject_count = 0
    mismatch_summary = []

    seen_reviewers = set()

    if approval_threshold < 1:
        raise ValueError(
            f"approval_threshold must be >= 1, got {approval_threshold}"
        )

    if rejection_threshold < 1:
        raise ValueError(
            f"rejection_threshold must be >= 1, got {rejection_threshold}"
        )

    if len(review_refs) != len(reviews):
        raise ValueError(
            f"review_refs length mismatch: got {len(review_refs)} refs "
            f"for {len(reviews)} reviews"
        )
    seen_review_refs = set()

    for review_ref in review_refs:
        if not isinstance(review_ref, str) or not review_ref.strip():
            raise ValueError(
                f"review_ref must be a non-empty string, got {review_ref!r}"
            )
        if review_ref in seen_review_refs:
            raise ValueError(f"duplicate review_ref: {review_ref!r}")

        seen_review_refs.add(review_ref)

    for review in reviews:
        reviewer_id = review["reviewer_id"]

        if not isinstance(reviewer_id, str) or not reviewer_id.strip():
            raise ValueError(
                f"reviewer_id must be a non-empty string, got {reviewer_id!r}"
            )

        if reviewer_id in seen_reviewers:
            raise ValueError(f"duplicate reviewer_id: {reviewer_id!r}")

        if review["round_id"] != proposal["round_id"]:
            raise ValueError(
                f"review round_id mismatch: expected {proposal['round_id']!r}, "
                f"got {review['round_id']!r}"
            )

        if review["object_type"] != proposal["object_type"]:
            raise ValueError(
                f"review object_type mismatch: expected {proposal['object_type']!r}, "
                f"got {review['object_type']!r}"
            )

        seen_reviewers.add(reviewer_id)

        decision = review["decision"]

        if decision == "approve":
            support_count += 1
        elif decision == "reject":
            reject_count += 1
            mismatch_summary.extend(review.get("mismatches", []))
        else:
            raise ValueError(f"unknown review decision: {decision!r}")

    if support_count >= approval_threshold:
        result = "accepted"
        result_code = "threshold_approve"
    elif reject_count >= rejection_threshold:
        result = "rejected"
        result_code = "threshold_reject"
    else:
        result = "timed_out"
        result_code = "quorum_not_reached"

    return {
        "round_id": proposal["round_id"],
        "object_type": proposal["object_type"],
        "object_hash": proposal["object_hash"],
        "result": result,
        "result_code": result_code,
        "support_count": support_count,
        "reject_count": reject_count,
        "approval_threshold": approval_threshold,
        "rejection_threshold": rejection_threshold,
        "review_refs": review_refs,
        "mismatch_summary": mismatch_summary,
    }
