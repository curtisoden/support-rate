# Support Rate

Calculate the proportion of generated propositions supported by a declared
evidence source. This small Python library starts with classifications that
your measurement procedure has already established. It calculates a score,
counts and explicit missing-result states. Three supported propositions and one
unsupported proposition give a rate of .75.

## Start here

This guide is for researchers with basic Python skills. The library uses
Python 3.12 and has no runtime dependencies. After installation, it runs without
ASRS data, Synthetic Truth, a model, a notebook or a network connection. Source
preparation, response decomposition and support judgments are separate
responsibilities. Account for every scorable proposition before interpreting
the response's rate; the scorer cannot detect omissions from supplied labels.

This branch prepares **0.1.2**, a documentation/package-metadata candidate.
The scoring source is unchanged from reviewed **0.1.1**. No candidate wheel
is published and no existing consumer selection changes.

## Install

Releases are currently private. Obtain a reviewed wheel from the repository's
[releases](https://github.com/curtisoden/support-rate/releases) using an authorized
GitHub account. Verify the file against that exact release's SHA-256 before
installing it. Keep access tokens out of commands and notebooks.

Create a separate Python 3.12 environment. On macOS or Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-deps /path/to/verified-wheel.whl
```

On Windows, using PowerShell and the Python launcher:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-deps C:\path\to\verified-wheel.whl
```

Replace the placeholder with the actual wheel filename. The existing 0.1.1
wheel is `support_rate-0.1.1-py3-none-any.whl`, with SHA-256
`8e2d9beecd353841cc6f1a61d1279995deef698eaaad1a59d039e10146b823c2`.
It implements the API below. A branch does not establish a released wheel.

## Calculate a score

```python
from support_rate import score_statuses

result = score_statuses([
    "supported", "supported", "supported", "unsupported"
])
print(result.support_rate)       # 0.75
print(result.proposition_count)  # 4
print(result.missing_reason)     # None
```

The result is an immutable `ScoredSupportRate`. Use `result.to_dict()` for plain
data. With this repository's [example](examples/score_labels.py) available and
the package installed, print all seven fields:

```sh
.venv/bin/python examples/score_labels.py
```

Use `.\.venv\Scripts\python.exe` on Windows. The example uses fictional,
already assigned labels, makes no model calls, and illustrates aggregation.
It supplies no semantic qualification of an extractor or judge.

## Interpret the result

| Situation | Primary rate | Response Success | Missing reason |
|---|---|---|---|
| Complete nonempty inventory, valid judgments | Supported / total | 1 | `None` |
| Completed extraction finds no propositions | `None` | 0 | `ZERO_PROPOSITIONS` |
| A required judgment fails | `None` | 1 | `INSTRUMENT_FAILURE` |
| Extraction fails, at least one proposition observed | `None` | 1 | `EXTRACTION_FAILURE` |
| Extraction fails, none confirmed | `None` | `None` | `EXTRACTION_FAILURE` |

A numeric zero means every proposition in a complete nonempty inventory was
judged unsupported. Missing measurement remains distinct. Report response
presence and proposition counts too: a response can achieve a high rate by
saying little. Support against a declared source does not certify source truth,
answer completeness, usefulness or safety.

## Assemble a full workflow

Preserve the response and evidence; obtain a complete response-only proposition
inventory; judge each proposition against the declared evidence; reconcile every
required judgment; then pass labels and extraction status to the scorer. Your
application retains provenance and failures and selects qualified components.

The [API and composition guide](docs/api.md) describes the boundaries without
requiring a particular dataset or model. Sampling, retries, model settings,
qualification thresholds and statistical analysis belong to the research design.
The scorer uses no seed or model backend.

## Papers and application guides

- [Technical working paper](papers/support-rate-implementation.md): general
  measurement protocol, rationale, implementation and limitations.
- [Governance working paper](papers/support-rate-governance.md): organizational
  controls, monitoring, oversight and auditability.
- [Word and PDF editions and build instructions](papers/README.md).
- [Synthetic Truth guide](docs/synthetic-truth.md): treatment/measurement boundaries.
- [ASRS guide](docs/asrs.md): source-specific boundaries and current limits.

The working papers present complementary contributions: the technical paper
specifies measurement and includes a complete BioASQ example; the governance
paper develops its use in organizational controls and oversight.

## Maintenance and license

Develop the library here. [Maintenance](MAINTENANCE.md) explains source ownership,
package checks and reviewed releases. Consumers select exact private wheel bytes
by full SHA-256; existing pins remain until separately reviewed. The
[historical extraction notes](history/extraction-readme.md) preserve earlier
context and do not override current code or guides. See the [MIT license](LICENSE).
Authored software is licensed under MIT. Authored papers and prose documentation
are licensed under [CC BY 4.0](LICENSE-PROSE). Third-party or cited source
material remains subject to its own rights.
