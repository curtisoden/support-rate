"""Primary score, missingness, and diagnostic contracts for independent use."""

import pytest
from support_rate import score_statuses


@pytest.mark.parametrize("statuses, failed, rate, success, reason", [
    (["supported", "supported", "unsupported"], False, 2 / 3, 1, None),
    (["unsupported"], False, 0.0, 1, None),
    (["supported"], False, 1.0, 1, None),
    ([], False, None, 0, "ZERO_PROPOSITIONS"),
    ([], True, None, None, "EXTRACTION_FAILURE"),
    (["supported", "instrument_failure"], False, None, 1, "INSTRUMENT_FAILURE"),
    (["supported", "instrument_failure"], True, None, 1, "EXTRACTION_FAILURE"),
])
def test_score_and_missingness_contract(statuses, failed, rate, success, reason):
    outcome = score_statuses(statuses, extraction_failed=failed)
    assert outcome.support_rate == rate
    assert outcome.response_success == success
    assert outcome.missing_reason == reason
    assert outcome.proposition_count == len(statuses)
    assert (outcome.supported_count + outcome.unsupported_count
            + outcome.instrument_failure_count == outcome.proposition_count)


def test_streamed_statuses_preserve_failure_counts_and_order_independence():
    statuses = ["supported", "instrument_failure", "unsupported", "instrument_failure"]
    outcome = score_statuses(iter(statuses))
    assert outcome == score_statuses(reversed(statuses))
    assert outcome.to_dict() == {
        "support_rate": None,
        "response_success": 1,
        "proposition_count": 4,
        "supported_count": 1,
        "unsupported_count": 1,
        "instrument_failure_count": 2,
        "missing_reason": "INSTRUMENT_FAILURE",
    }


@pytest.mark.parametrize("extraction_failed", [False, True])
def test_unknown_status_cannot_become_a_substantive_outcome(extraction_failed):
    with pytest.raises(ValueError, match="unrecognized status"):
        score_statuses(["supported", "transport_failure"], extraction_failed=extraction_failed)
