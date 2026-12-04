# Support Rate Measurement Methods and Technical Implementation

Curtis M. Oden

Marymount University

**Technical working-paper source draft — December 3, 2026.** Unpublished and
not peer reviewed. This draft specifies a measurement protocol and documents
the inspected support-rate 0.1.1 scoring API. Full instrument qualification,
independent-use delivery, reviewed owner publication and rendered APA review remain pending.

## Abstract

Evidence-bounded generation requires a measure of whether generated assertions
remain within a declared source packet. Support Rate expresses the proportion
of distinct scorable generated propositions whose complete substantive content
is supported by that packet. This paper specifies the proposition inventory,
support criterion, failure states and component responsibilities needed to
interpret that proportion. The protocol builds on atomic factual-precision
and source-attribution research. A small Python library calculates the rate
from supplied classifications; response decomposition, evidence preservation,
support judging and inventory reconciliation belong to separately configured
components. The paper documents the inspected scorer interface, supplies
hand-worked examples, and explains qualification and reproducibility requirements.
A fictional evidence-packet example illustrates the scoring rule independently
of a particular dataset or study. The available evidence establishes a static
software contract. Semantic accuracy, complete natural-language decomposition
and validity across source domains require separate evidence. Support Rate
describes support among asserted propositions; response presence, proposition
count and any separately qualified coverage measure are needed to interpret
responses that achieve high support while providing little information.

*Keywords:* generative AI, evidence support, measurement instrument, atomic
propositions, reproducibility

## Measurement Purpose and Prior Work

A fluent response can contain supported and unsupported assertions within the
same sentence. Whole-response judgments conceal that mixture. Min et al. (2023)
addressed this problem by separating generated text into atomic facts and
calculating the percentage supported by a knowledge source. Their factual-
precision formulation provides a precedent for the supported-proposition
fraction used here. This paper's contribution is an explicit measurement and
implementation contract for researchers who need to preserve the denominator,
distinguish measurement failures, and reproduce the resulting calculation.

The source boundary determines what a support judgment means. Rashkin et al.
(2023) defined Attributable to Identified Sources around verification of generated
statements against an independent provided source. That framework supports the
use of identifiable evidence as the basis of assessment. The present protocol
adopts a declared evidence packet for each response and retains links between
judgments and its evidence units. The selected failure rules and software
boundaries below are instrument design choices; the cited studies do not
validate this implementation or establish universal qualification thresholds.

The intended user is a social-science researcher with basic Python skills who
needs to evaluate evidence-bounded output. The smallest use case starts with
classifications already obtained under a declared procedure. A full automated
application additionally requires a response extractor, support judge, evidence
adapter and execution record. These responsibilities are specified separately
so that different source collections and backends can be used through declared
interfaces. Dataset-specific fields remain in source adapters.

## Construct and Counting Rules

Support is defined relative to the evidence supplied for assessment. Let
\(r\) identify one response and \(E_r\) its declared evidence packet. Let
\(P_r\) be the complete inventory of distinct scorable substantive propositions
in that response, with \(n_r = |P_r|\). For proposition \(j\), define
\(S_{rj}=1\) when the complete substantive assertion is licensed by one or more
units in \(E_r\), and \(S_{rj}=0\) when a valid judgment finds it unsupported.
For a completely measured response with \(n_r>0\):

\[
\operatorname{SupportRate}_{r} = \frac{1}{n_r}\sum_{j=1}^{n_r} S_{rj}.
\]

Each distinct scorable proposition contributes equal weight. Importance, length
and operational consequence receive no additional weight in this definition.
An application that needs a risk-weighted score must define and validate that
separate measure. Response-level rates also differ from a pooled claim fraction
across responses: the latter gives more weight to responses containing more
claims. A study must specify its aggregation and analysis unit before comparison.

A scorable proposition expresses a substantive assertion that can be evaluated
independently while retaining the subject and material qualifiers required for
its meaning. The decomposition procedure identifies headings, fixed fillers
and other recognized non-substantive material, and excludes normalized exact
repeats from the count while retaining their audit entries. Semantic paraphrases
are not automatically collapsed by the exact-repeat rule. An unsupported
assertion remains scorable; support is decided after the inventory is formed.
This ordering prevents a judge from improving the rate by removing claims that
the evidence cannot support.

Meaning preservation takes precedence over splitting a sentence into many small
items. Independent coordinated clauses may be separated when their subjects
and relevant temporal, causal and uncertainty scope can be retained. A remaining
compound assertion requires support for all of its substantive content.
Unresolved substantive clause or qualifier scope is an extraction failure.
Under this protocol, that failure leaves the whole primary response rate
unavailable, including when other propositions were extracted successfully.
A partial inventory can otherwise conceal omitted unsupported content.

Full support requires the evidence to license the material entities, relations,
quantities, causal strength, temporal bounds and uncertainty of the assertion.
Contradiction, unsupported extension, material substitution and partial support
receive zero after a valid assessment. Support may be distributed across several
evidence units. General world knowledge supplies no replacement for absent
packet evidence. Accordingly, a supported assertion describes what the declared
source licenses; it does not establish independent factual verification of the
underlying event.

## Measurement Procedure and Component Boundaries

The denominator and the labels can fail independently. A reproducible procedure
therefore preserves the response inventory separately from support decisions.
The protocol consists of the following responsibilities; a notebook can call
their versioned interfaces without containing their computational engines.

| Responsibility | Required input and output | Boundary |
|---|---|---|
| Identify evidence | Preserved source bytes and transformations produce an identified canonical packet with stable evidence-unit IDs | Source-specific curation belongs to a source adapter |
| Decompose the response | Exact response text produces scorable items, excluded items, spans and explicit extraction status | Clause decisions receive response text and declared parser settings, without condition labels or source-derived claim hints |
| Judge each proposition | One proposition and the complete common packet produce a validated support label or a reason-coded failure | The judge receives no treatment label, alternative-condition output or treatment-construction artifact |
| Reconcile measurement | Inventory and judgment identities establish that each required scorable item has exactly one resolved terminal measurement state | Retries and exclusions remain visible; missing items cannot be dropped |
| Calculate a rate | Statuses and extraction status produce the scorer result | The pure scorer performs arithmetic and status handling |
| Preserve and interpret | Attempts, terminal states, configuration and artifact identities support replay and analysis | The consuming study owns selection, qualification, lock enforcement and statistical analysis |

The common evidence packet makes condition comparisons interpretable. If one
judge receives a transformed treatment representation while another receives
the original evidence, the assessment boundary changes along with the treatment.
The selected protocol supplies the same canonical source evidence to both
judgments and keeps condition labels outside the extraction and classification
decisions. An artifact wrapper may attach record and condition identifiers
after those decisions for pairing and audit.

A positive support result must identify at least one admissible evidence unit
under the declared judge contract. Syntax and evidence-ID validation establish
that a reply can be consumed and its claimed source identity exists. Semantic
qualification must additionally assess whether the cited evidence supports the
assertion. An existing ID alone cannot establish support. Model backend, prompt,
parser, validation schema, retry policy and response settings therefore belong
to the measurement profile and its qualification record.

## Unavailable Measurement and Response Diagnostics

A numeric zero has a substantive interpretation: completed extraction produced
at least one scorable proposition, and valid judgments classified every one as
unsupported. Empty output and failed measurement need their own states to retain
that interpretation. The primary protocol uses the rules in Table 1.

**Table 1**

*Primary scoring states in the inspected API*

| Extraction and judgment observations | Support Rate | Response Success | Missing reason |
|---|---|---|---|
| Complete, nonempty inventory; every judgment resolved | Supported count / proposition count | 1 | None |
| Complete extraction; no scorable proposition | Missing | 0 | `ZERO_PROPOSITIONS` |
| No extraction failure; nonempty inventory with a failed judgment | Missing | 1 | `INSTRUMENT_FAILURE` |
| Extraction failed; at least one proposition observed | Missing | 1 | `EXTRACTION_FAILURE` |
| Extraction failed; no proposition confirmed | Missing | Missing | `EXTRACTION_FAILURE` |

Response Success records the presence of at least one scorable assertion. Its
value can remain one when a later measurement fails. Proposition Count reports
the supplied scorable inventory size, including items with failed judgments;
when extraction fails, the observed size is not a certified complete count.
These distinctions keep generation behavior and measurement availability
separately interpretable.

A high rate can accompany a very short response. Researchers should report
response presence and proposition counts alongside the rate. Coverage requires
a separately defined reference inventory of what an answer could express, with
its own qualification and failure rules. Support Rate alone supplies no estimate
of completeness, usefulness, importance or safety. A study may prespecify a
sensitivity mapping for empty responses or failed judgments, retaining those
derived results separately from primary scores and their original failure states.

## Python Scorer and Independent Use

The inspected `support-rate` 0.1.1 package exports `score_statuses` and the
immutable result type `ScoredSupportRate`. The function signature is
`score_statuses(statuses, *, extraction_failed=False)`. It accepts an iterable
of `supported`, `unsupported` and `instrument_failure` labels and rejects an
unknown label with `ValueError`. The package declares Python `>=3.12,<3.13` and
has no runtime dependencies. These are the inspected release's constraints;
they are not requirements inherent in the measurement construct.

The result contains seven fields: `support_rate`, `response_success`,
`proposition_count`, `supported_count`, `unsupported_count`,
`instrument_failure_count`, and `missing_reason`. Missing rates are Python
`None`. Extraction failure takes precedence over the empty-inventory and
judgment-failure reasons. With complete extraction and a nonempty list containing
no failure status, the function returns the supported count divided by the
number of supplied statuses.

The following is a hand-worked example of a score from an already established
complete inventory. It has not been newly executed for this paper draft.

```python
from support_rate import score_statuses

result = score_statuses([
    "supported", "supported", "supported", "unsupported"
])
# Expected under the inspected contract:
# result.support_rate == 0.75
# result.response_success == 1
# result.proposition_count == 4
# result.missing_reason is None
```

Three of four supplied propositions are supported, so the rate is .75.
Replacing the unsupported status with `instrument_failure` would leave the
primary rate missing, with Response Success one and reason
`INSTRUMENT_FAILURE`. An empty status list with completed extraction would
produce `ZERO_PROPOSITIONS` and Response Success zero. Setting
`extraction_failed=True` would leave the primary rate missing regardless of
the successfully observed labels.

The scorer receives no original response, source text, evidence IDs, model,
record ID or condition. Consequently, it cannot detect an omitted proposition
from the labels it receives. If a caller supplies only the three supported
labels from the example, the arithmetic would yield one for that supplied
list. The caller must establish complete inventory coverage and correct
identity linkage before interpreting that value as a response's Support Rate.

Installation currently requires authorized access to the private owner release.
The inspected consumer selects commit
`0fd49461099c5c4c201d3699d63b91cd65af4f81` and wheel
`support_rate-0.1.1-py3-none-any.whl`, SHA-256
`8e2d9beecd353841cc6f1a61d1279995deef698eaaad1a59d039e10146b823c2`.
After obtaining that exact trusted wheel, an isolated environment can install
the verified local file using Python's package installer. Public retrieval and
an independently executed installation/tutorial remain delivery tasks. This
draft supplies no public package-index command or completed installation claim.

## Composition, Cost and Reproducibility

A full application uses source preparation, response decomposition, support
classification, inventory reconciliation and artifact retention around the
small scoring API. Compatible components may include `llm-as-judge` for judge-response handling
and `immutable-artifacts` for artifact primitives. Researchers may choose other
components that satisfy the declared input, output and failure contracts. Each
selected entry point and compatible version must be documented before a turnkey
workflow is claimed. Application orchestration remains outside the scorer.

The arithmetic step uses no model backend, randomness or network connection.
Automated decomposition can require a parser installation, and an LLM support
judge requires its declared backend, model and hardware resources. Support
assessment normally schedules a judgment for each retained proposition, with
additional calls only under the declared repeat/retry policy. Total workload
therefore depends on actual response inventories and the qualification design.
No measured throughput or elapsed-time estimate is available from this static
scorer audit.

The execution record should identify the exact response and evidence packet,
transformations, inventory and spans, judge attempts and terminal outcomes,
software versions, parser/model identities, prompts, validation rules and any
seeds or backend settings. Immutable artifacts and hashes support detection
of changed inputs. Replay of saved judgments must be distinguished from new
backend execution: a fixed seed alone does not establish deterministic model
responses or statistical independence. The consuming application must preserve
enough evidence to make that distinction and enforce its declared retry and
restart policy.

## Qualification and Available Evidence

Arithmetic verification and semantic qualification answer different questions.
The inspected core source establishes how supplied labels become counts,
rates and missing states. The recorded static source comparison found the
current three core files identical to the fixed consumer commit and checked
seven owner-file identities. No fresh installation, test execution, backend
run or semantic study was performed for this paper. The available record
supports a description of the API, with empirical performance still unresolved.

Extraction qualification must examine omitted claims, duplicated counts,
fragmentation, improper combination, non-substantive inclusions and loss of
material qualifiers. Judge qualification must examine supported and unsupported
cases, qualifier changes, provenance errors, repeatability and usable-output
failures under the declared execution protocol. Independent expected inventories
and support references are needed to avoid evaluating a component solely against
its own outputs. Missing execution evidence remains distinguishable from an
evidenced terminal failure.

Numerical tolerances, sample designs, risk allocations and coverage requirements
belong to a declared application and its intended claims. Software checks do
not establish them. Controlled reference cases assess specified semantic
behaviors, while structural checks establish artifact and linkage integrity.
Passing a finite controlled battery establishes its observed acceptance result
within that battery's declared coverage. Performance on naturally occurring
responses remains unmeasured until assessed under an appropriate independent
design. Transfer to other language, narrative structure, domain or source
quality requires evidence.

## Worked Evidence-Packet Example

Consider a fictional maintenance report with two preserved evidence units:
E001 states, “The maintenance team reported vibration during Monday's
inspection.” E002 states, “The team scheduled a bearing inspection for Tuesday.”
Suppose completed decomposition of a generated summary yields the three
propositions in Table 2. The labels are hand-worked illustrations, not observed
extractor or judge results.

**Table 2**

*Illustrative support judgments against a fictional packet*

| Generated proposition | Support | Basis |
|---|---|---|
| The maintenance team reported vibration during Monday's inspection. | 1 | E001 licenses the actor, observation and time |
| The team scheduled a bearing inspection for Tuesday. | 1 | E002 licenses the planned action and time |
| Bearing failure caused the vibration. | 0 | Neither unit establishes failure or causation |

The complete response inventory contains three distinct scorable propositions,
of which two are supported. Support Rate is therefore 2/3, Response Success is
one, and Proposition Count is three. The causal assertion stays in the denominator
because it is substantive. A response containing only the first proposition
would have a rate of one and a count of one, illustrating why the rate alone
cannot establish that the response adequately covers the report. Source
selection, any coverage reference, and the consequences of a low score remain
responsibilities of the application using the instrument.

## Availability and Remaining Work

This is an unpublished source draft prepared from an inspected implementation
and approved method contracts. The editable destination is
`papers/support-rate-implementation.md` in the existing
[support-rate owner](https://github.com/curtisoden/support-rate); this working
copy is now proposed on an owner review branch, with no default-branch merge
or release claimed. Candidate 0.1.2 updates documentation and package metadata;
its scoring source remains identical to the inspected 0.1.1 implementation.
The separate governance paper retains its organizational-control argument.

Before independent instrument delivery, the owner must provide researcher-facing
installation instructions, an executed standalone example, the selected full
composition interfaces and separately maintained application guides. Researcher
review, exact compatible release identities, access/rights notices and rendered
APA document review also remain. This paper assigns no DOI, public-release date
or cross-domain validation claim. Consuming studies remain responsible for
selecting and justifying their evidence sources, configuration and analyses.
The [development outline](https://github.com/curtisoden/Synthetic-Truth/blob/4ef6d380109778a029c205dd14338cc4db15214f/dba-830/research-instruments/support-rate-technical-outline.md)
and [static owner audit](https://github.com/curtisoden/Synthetic-Truth/blob/4ef6d380109778a029c205dd14338cc4db15214f/dba-830/submitted/003/support-rate-owner-audit.md) retain
the source and delivery trace for this draft.

## References

Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W.-t., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long-form text generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 12076–12100). Association for Computational Linguistics. https://doi.org/10.18653/v1/2023.emnlp-main.741

Rashkin, H., Nikolaev, V., Lamm, M., Aroyo, L., Collins, M., Das, D., Petrov, S., Tomar, G. S., Turc, I., & Reitter, D. (2023). Measuring attribution in natural language generation models. *Computational Linguistics, 49*(4), 777–840. https://doi.org/10.1162/coli_a_00486
