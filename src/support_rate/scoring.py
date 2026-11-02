"""Source-neutral scoring without model, study, or artifact dependencies."""

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Literal

JudgeStatus = Literal["supported", "unsupported", "instrument_failure"]


@dataclass(frozen=True)
class ScoredSupportRate:
    """Primary score and counts; technical failures remain missing outcomes."""

    support_rate: float | None
    response_success: int | None
    proposition_count: int
    supported_count: int
    unsupported_count: int
    instrument_failure_count: int
    missing_reason: str | None

    def to_dict(self) -> dict:
        """Return the score and diagnostics as plain data."""
        return asdict(self)


def score_statuses(
    statuses: Iterable[JudgeStatus],
    *,
    extraction_failed: bool = False,
) -> ScoredSupportRate:
    """Score one complete set of scorable proposition judgments.

    Extraction failure takes precedence over judge failure. A completed
    extraction with no propositions has missing Support Rate and Response
    Success zero. An extraction failure with no confirmed scorable proposition
    has unknown Response Success. Callers must establish judgment completeness
    and provenance before supplying statuses.
    """
    observed = tuple(statuses)
    supported = observed.count("supported")
    unsupported = observed.count("unsupported")
    failures = observed.count("instrument_failure")
    n_scorable = len(observed)
    if supported + unsupported + failures != n_scorable:
        raise ValueError("Judge results contain an unrecognized status")

    response_success = None if extraction_failed and n_scorable == 0 else int(n_scorable > 0)
    if extraction_failed:
        support_rate = None
        missing_reason = "EXTRACTION_FAILURE"
    elif n_scorable == 0:
        support_rate = None
        missing_reason = "ZERO_PROPOSITIONS"
    elif failures:
        support_rate = None
        missing_reason = "INSTRUMENT_FAILURE"
    else:
        support_rate = supported / n_scorable
        missing_reason = None

    return ScoredSupportRate(
        support_rate=support_rate,
        response_success=response_success,
        proposition_count=n_scorable,
        supported_count=supported,
        unsupported_count=unsupported,
        instrument_failure_count=failures,
        missing_reason=missing_reason,
    )
