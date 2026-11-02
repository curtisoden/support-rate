# Support Rate

## Standalone checkout (WI-121 export)

Source: [Synthetic-Truth](https://github.com/curtisoden/Synthetic-Truth/tree/8943b47d7cd88f91e0ceb41c0a33015eeda97904),
distribution `support-rate==0.1.0`. See `PROVENANCE.json` for source paths and
SHA-256 values. Repository visibility: `private`. License: `MIT`; see `LICENSE`.
No package-index publication is established by this export.

Use Python 3.12 with Hatchling and pytest available as build/test tools:

```sh
python -m hatchling build -t wheel -t sdist
python -m pip install --no-index --find-links ../wheelhouse support-rate==0.1.0
python -m pytest -q
```

Build all six exports into a sibling `wheelhouse` directory by adding
`-d ../wheelhouse` to each Hatchling command. `st-framework` requires the
`facet-extract`, `llm-as-judge`, and `support-rate` wheels at their exact pins.
Other exports have no runtime dependencies. Test/build tools are separate from
runtime dependencies. Original monorepository commands in the extraction notes
below refer to the source repository; use this section in a standalone checkout.

Later integration will follow the ASRS adapter/composition pattern: source-owned
preparation and profiles, canonical task/evidence, eligibility/context checks,
selected component/model identity, qualification, condition-blind measurement,
immutable provenance, restart reconciliation, and execution authorization.
These exports establish package boundaries and synthetic technical checks.
Working-study integration remains pending; BioASQ refactoring remains deferred.

## Original extraction notes


`support-rate` is a source-neutral Python library for aggregating proposition
support judgments. It uses only the Python standard library and can be built
and installed independently of Synthetic Truth, ASRS, and BioASQ.

Version 0.1.0 extracts the existing Synthetic Truth calculation. Its technical
checks establish scoring behavior. Integration into a complete working study
instrument remains future work, following the ASRS adapter/composition pattern.

## Install and use

From this directory, using Python 3.12:

```sh
python -m pip install .
```

```python
from support_rate import score_statuses

score = score_statuses(["supported", "unsupported", "supported"])
assert score.support_rate == 2 / 3
assert score.response_success == 1

failed = score_statuses(["supported", "instrument_failure"])
assert failed.support_rate is None
assert failed.missing_reason == "INSTRUMENT_FAILURE"
```

The input contains one status per scorable proposition. Accepted statuses are
`supported`, `unsupported`, and `instrument_failure`. Unknown statuses raise
`ValueError`. Iterables, including generators, are accepted. The frozen result
contains Support Rate, Response Success, proposition and status counts, and a
missing reason; `to_dict()` returns plain data.

## Missing outcomes

| Input state | Support Rate | Response Success | Missing reason |
|---|---|---|---|
| Complete, nonempty judgments | Supported / all judgments | 1 | None |
| Any judge instrument failure | Missing | 1 | `INSTRUMENT_FAILURE` |
| Completed extraction, no propositions | Missing | 0 | `ZERO_PROPOSITIONS` |
| Extraction failure with confirmed scorable propositions | Missing | 1 | `EXTRACTION_FAILURE` |
| Extraction failure without confirmed scorable propositions | Missing | Unknown | `EXTRACTION_FAILURE` |

Pass `extraction_failed=True` when substantive response content remains
unresolved. Extraction failure takes precedence over judge failure. Technical
failures remain missing primary scores. Sensitivity analyses and treatment of
transport failures belong to the study instrument.

## Integration into a study instrument

A future instrument will compose this library using the same pattern as ASRS:

1. A source-owned adapter supplies canonical question/evidence inputs and
   eligibility rules, keeping scoring references and analyst hints separate.
2. Explicit rule profiles and qualified parsers produce propositions; the
   instrument retains unresolved extraction failures and complete unit IDs.
3. A condition-blind judge evaluates each scorable proposition against the
   canonical evidence. The instrument validates judgment completeness and
   provenance before passing statuses to this library.
4. The instrument associates the returned score with record/condition identity,
   confidence annotations, and reason-coded generation or measurement failures.
5. Versioned configuration, context checks, institutional prerequisites,
   qualification, protocol lock, deterministic seeds, immutable artifacts,
   restart checks, and reconciliation govern execution and analysis.

The scorer has no source retrieval, model calls, evidence validation, record or
condition labels, persistence, or execution authorization. Those responsibilities
must be integrated and validated for the selected study. Qualification and
end-to-end execution readiness remain pending.

## Current application bridge and provenance

The existing `synthetic_truth.measurement.scoring.compute_support_rate` wrapper
delegates its calculation to this library and retains its public outcome type,
confidence metadata, proposition matching, and artifact persistence. Existing
BioASQ diagnostics and study artifacts stay in their original locations.

The application wheel bundles this directory's `src/support_rate` files from
their single source. For application development from an uninstalled checkout,
install this library with `python -m pip install -e libraries/support-rate`
from the application root. The pinned test runner supplies both source paths.
The library directory can be copied into a standalone repository and built
without accessing the parent application.

Extraction provenance and observed parity checks are recorded in the original
repository's `proposal/design-specification/work-items/112-standalone-support-rate-library.md`.
Remote repository creation and public release remain pending.

## Tests

Install pytest in a development environment, then run `python -m pytest` from
this directory. The application also includes these tests in
`bash scripts/test_pinned.sh -rs`. Tests use synthetic statuses and make no
model requests.
