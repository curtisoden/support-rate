# API and component interfaces

## Inputs

```python
from support_rate import ScoredSupportRate, score_statuses

result = score_statuses(statuses, extraction_failed=False)
```

`statuses` is an iterable with one terminal status per supplied scorable
proposition: `supported`, `unsupported` or `instrument_failure`. Unknown labels
raise `ValueError`. Supply a list or other label iterable; a single string is
not a list of labels. `extraction_failed` is a keyword-only flag describing a
failure in response decomposition.

The function materializes the iterable and counts labels. It receives no source
text, original response, proposition IDs, condition, metadata, model or profile.
The caller establishes inventory completeness and correct response/evidence links.

## Outputs

`ScoredSupportRate` is an immutable dataclass; `to_dict()` returns plain data.

| Field | Type | Interpretation |
|---|---|---|
| `support_rate` | `float` or `None` | Supported / supplied count when extraction and judgments are complete and count is nonzero |
| `response_success` | `int` or `None` | 1 for at least one observed proposition; 0 for completed extraction with none; unknown for failed extraction with none confirmed |
| `proposition_count` | `int` | Number of supplied statuses, including failed judgments |
| `supported_count` | `int` | Number of `supported` labels |
| `unsupported_count` | `int` | Number of `unsupported` labels |
| `instrument_failure_count` | `int` | Number of `instrument_failure` labels |
| `missing_reason` | `str` or `None` | `EXTRACTION_FAILURE`, `ZERO_PROPOSITIONS`, `INSTRUMENT_FAILURE`, or `None`, in that precedence |

Extraction failure always leaves the primary rate missing. Counts then describe
the supplied observations without certifying a complete inventory. A failure-free
nonempty list of unsupported labels yields numeric zero. Preserve `None` as
missing data (JSON `null`, for example), with its reason.

## Interfaces around the scorer

These are responsibility contracts, not additional exported functions in this
package. Choose actual components and compatible versions in your application.

| Component | Input | Required output or responsibility |
|---|---|---|
| Evidence adapter | Preserved source and declared transformations | Canonical packet with stable evidence IDs and lineage |
| Response extractor | Exact response and declared parser configuration | Complete inventory with spans, exclusions, duplicate audit and explicit failure |
| Support classifier | One proposition and the declared packet | Valid support/evidence decision or terminal failure |
| Reconciliation | Inventory, judgments and attempts | Correct response/packet identity, every required item represented, missing evidence visible |
| Scorer | Status labels and extraction flag | The seven fields above |
| Application | Preserved inputs/results and research design | Provenance, storage, qualification, selection, retries and analysis |

Support requires the full substantive assertion, including material entities,
quantities and causal, temporal and uncertainty qualifiers. JSON/ID validation
establishes consumability and provenance structure. Semantic qualification must
separately establish support-classification performance; an existing ID alone
does not establish support.

For a comparative design, keep condition labels and alternative-condition
outputs outside extraction/classification decisions. Use the same canonical
evidence boundary for both judgments and attach tracking labels afterward.

## Cost and qualification

The package supports Python `>=3.12,<3.13`, has no runtime dependencies and
makes no network, model or artifact-writing calls. Parser/model resources belong
to a full application. Arithmetic replay for a fixed list is deterministic;
backend response repeatability and independence require separate evidence.

Qualify extraction and judging against independent application-appropriate
references. Specify completeness, error classes, missing-evidence rules and
statistical requirements before claiming performance. The scorer selects no
threshold and certifies neither provenance nor study readiness. See the
[technical paper](../papers/support-rate-implementation.md) and [README](../README.md).
