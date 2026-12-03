# Support Rate in Synthetic Truth research

Synthetic Truth studies compare generated outputs under declared evidence
representations. Support Rate evaluates resulting assertions against a common
canonical packet. The [general contract](api.md) applies without an ASRS source
or a particular generator or judge.

## Keep construction and measurement separate

Source-grounded claims used to construct a treatment and propositions extracted
from a generated response are different inventories. Response decomposition
must account for what the generator actually asserted, including unsupported
additions. Treatment claims cannot supply an answer key for discovering that
denominator.

Preserve each response. Apply the declared response-only decomposition; classify
every scorable proposition against the same canonical packet under both
conditions. Keep condition labels, alternative outputs and construction artifacts
outside those decisions. Attach tracking identities afterward.

## Aggregate and preserve the evidence

Once your orchestration layer reconciles inventory and judgments, pass one
terminal label per scorable item to `score_statuses`, with the extraction flag.
Required unresolved judgments use `instrument_failure`; failed substantive
extraction sets `extraction_failed=True`. Preserve the original unavailable
result and reason. Any study-selected sensitivity mapping is a separate derived
analysis outcome.

The scorer manages no storage, pairing, sampling, model calls, retries, locks
or statistical analysis. Reusable tools and study adapters own those functions;
a notebook orchestrates their APIs without copying their engines into cells.

Record packet/transformations, response/inventory, parser, judge/prompt/validator,
software versions, settings and seeds. Qualification evidence remains distinct
from arithmetic correctness. Thresholds, risk budgets, repeat/retry schedules
and cohorts are explicit study selections.

This guide specifies boundaries, not a turnkey qualified runner. The
[technical paper](../papers/support-rate-implementation.md) is general; the
[ASRS guide](asrs.md) describes one source application. This candidate changes
no consumer pins or scientific status.
