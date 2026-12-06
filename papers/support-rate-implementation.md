# Support Rate Measurement Methods and Technical Implementation

Curtis M. Oden

Marymount University

**Working paper — December 6, 2026**

## Abstract

Support Rate measures the proportion of generated propositions whose complete
substantive content is supported by a declared evidence packet. Its interpretation
depends on the proposition inventory, the support criterion, and the treatment
of incomplete or failed measurement. This paper specifies those elements and
presents a modular implementation for researchers with basic Python skills.
The protocol builds on atomic factual-precision and source-attribution research,
retains material qualifiers during response decomposition, and distinguishes
unsupported assertions from unavailable judgments. A small Python scorer
aggregates classifications supplied by separately configured extraction,
evidence and judging components. A worked BioASQ example includes the original
question, all five supplied snippets, an illustrative response and claim-level
judgments, showing how three supported assertions and an unsupported treatment
recommendation yield a rate of .75. The paper explains component interfaces,
measurement qualification, reproducibility and interpretation across applications.
Response presence, proposition count and separately defined coverage measures
provide context for a rate that describes support among the assertions made.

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
$r$ identify one response and $E_r$ its declared evidence packet. Let
$P_r$ be the complete inventory of distinct scorable substantive propositions
in that response, with $n_r = |P_r|$. For proposition $j$, define
$S_{rj}=1$ when the complete substantive assertion is licensed by one or more
units in $E_r$, and $S_{rj}=0$ when a valid judgment finds it unsupported.
For a completely measured response with $n_r>0$:

$$
\operatorname{SupportRate}_{r} = \frac{1}{n_r}\sum_{j=1}^{n_r} S_{rj}.
$$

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

**Table 1**

*Responsibilities and Interfaces in a Support Rate Measurement Workflow*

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
that interpretation. The primary protocol uses the rules in Table 2.

**Table 2**

*Primary Scoring States*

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

The `support-rate` 0.1.1 package (Oden, 2026a) exports `score_statuses` and the
immutable result type `ScoredSupportRate`. The function signature is
`score_statuses(statuses, *, extraction_failed=False)`. It accepts an iterable
of `supported`, `unsupported` and `instrument_failure` labels and rejects an
unknown label with `ValueError`. The package declares Python `>=3.12,<3.13` and
has no runtime dependencies. These constraints describe this software release. Other implementations can
use different environments while preserving the measurement contract.

The result contains seven fields: `support_rate`, `response_success`,
`proposition_count`, `supported_count`, `unsupported_count`,
`instrument_failure_count`, and `missing_reason`. Missing rates are Python
`None`. Extraction failure takes precedence over the empty-inventory and
judgment-failure reasons. With complete extraction and a nonempty list containing
no failure status, the function returns the supported count divided by the
number of supplied statuses.

The following example calculates a rate from a complete four-proposition
inventory with three supported classifications:

```python
from support_rate import score_statuses

result = score_statuses([
    "supported", "supported", "supported", "unsupported"
])
print(result.support_rate)       # 0.75
print(result.response_success)   # 1
print(result.proposition_count)  # 4
print(result.missing_reason)     # None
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

Installation and application guides accompany the versioned software. An
independent environment needs Python 3.12 for release 0.1.1; the package has no
runtime dependencies. A reproducible application records its selected version
and verifies the distribution's integrity before use. Installation and the
execution of the arithmetic example are distinct from qualification of the
components that supply the labels.

## Composition, Cost and Reproducibility

A full application uses source preparation, response decomposition, support
classification, inventory reconciliation and artifact retention around the
small scoring API. Compatible components may include `llm-as-judge` for judge-response handling
and `immutable-artifacts` for artifact primitives. Researchers may choose other
components that satisfy the declared input, output and failure contracts. The application records its selected entry points and compatible versions.
Application orchestration remains outside the scorer.

The arithmetic step uses no model backend, randomness or network connection.
Automated decomposition can require a parser installation, and an LLM support
judge requires its declared backend, model and hardware resources. Support
assessment normally schedules a judgment for each retained proposition, with
additional calls only under the declared repeat/retry policy. Total workload
therefore depends on actual response inventories and the qualification design.
Runtime should be measured for the selected parser, judge, hardware and response
inventories; arithmetic aggregation alone provides little information about the
cost of the full measurement workflow.

The execution record should identify the exact response and evidence packet,
transformations, inventory and spans, judge attempts and terminal outcomes,
software versions, parser/model identities, prompts, validation rules and any
seeds or backend settings. Immutable artifacts and hashes support detection
of changed inputs. Replay of saved judgments must be distinguished from new
backend execution: a fixed seed alone does not establish deterministic model
responses or statistical independence. The consuming application must preserve
enough evidence to make that distinction and enforce its declared retry and
restart policy.

## Measurement Quality and Interpretation

Arithmetic verification establishes whether supplied labels produce the intended
counts, rates and missing-result states. Semantic qualification establishes
whether the components generating those labels preserve and assess the response's
meaning. The two address different sources of measurement error: a correct
fraction can still be misleading when extraction omits a claim or a judge
endorses content that the evidence does not license.

Extraction qualification should examine omitted assertions, duplicated counts,
fragmentation, improper combination, non-substantive inclusions and loss of
material qualifiers. Judge qualification should examine supported and unsupported
cases, qualifier changes, evidence-reference errors, repeatability and usable
outputs under the declared execution protocol. Independent expected inventories
and support references permit assessment against information external to a
component's own decisions. Execution records distinguish an evidenced terminal
failure from missing evidence about whether an attempt occurred.

Numerical tolerances, sample designs, risk allocations and coverage requirements
follow the intended application and its performance claims. Controlled reference
cases can isolate specified semantic behaviors; structural checks establish
artifact and linkage integrity. Application-domain evaluation addresses the
language and source structures encountered in use. Transfer to a different domain
requires evidence that the selected components retain their relevant performance.

The evidence boundary also limits interpretation. A rate near one describes
support among the assertions counted, while the supplied sources can remain
incomplete or outdated. Source quality, response presence, proposition count
and any separately defined coverage measure therefore accompany interpretation.
Organizations can use these outputs within the wider controls discussed by
Oden (2026b), choosing operational responses for their own risk setting.

## Worked Example With BioASQ Evidence

BioASQ associates biomedical questions with reference answers and supporting
materials, including documents and snippets (Krithara et al., 2023). The following
factoid question from Task B Training 14b illustrates the protocol using a compact,
complete evidence packet. Its stable question identifier is
`6026d8bf1cb411341a0000ce`.

**Question:** What is the mode of administration of Ubrogepant?

The reference answer is “oral.” The support assessment below uses the supplied
snippet packet. The question's reference answer records the requested fact;
it supplies no additional evidence for assertions introduced in a response.

### Supplied Evidence

All five snippets are reproduced below in their supplied order. The E identifiers
refer to this question's packet, and publication dates retain the source context
in which the statements were made.

**E001** (Li et al., 2020, abstract; [PubMed 31758661](https://pubmed.ncbi.nlm.nih.gov/31758661/))

> Ubrogepant (MK-1602) is a novel, oral, calcitonin gene-related peptide receptor antagonist in clinical development with positive phase III outcomes for acute treatment of migraine.

**E002** (Li et al., 2018, abstract; [PubMed 29136283](https://pubmed.ncbi.nlm.nih.gov/29136283/))

> We applied this strategy for another late-stage clinical program: ubrogepant (MK-1602), a novel oral calcitonin gene-related peptide receptor antagonist for acute treatment of migraine.

**E003** (Goadsby et al., 2019, abstract; [PubMed 31537107](https://pubmed.ncbi.nlm.nih.gov/31537107/))

> Ubrogepant is a novel, oral calcitonin gene-related peptide (CGRP) receptor antagonist in development for the acute treatment of migraine.

**E004** (Scott, 2020, abstract; [PubMed 32020557](https://pubmed.ncbi.nlm.nih.gov/32020557/))

> Ubrogepant (Ubrelvy™) is an orally administered, small molecule, highly-selective, calcitonin gene-related peptide (CGRP) antagonist that was developed by Allergan under license to Merck & Co. as an acute treatment for migraine.

**E005** (Ankrom et al., 2020, abstract; [PubMed 31899602](https://pubmed.ncbi.nlm.nih.gov/31899602/))

> Ubrogepant is a novel, oral calcitonin gene-related peptide (CGRP) receptor antagonist intended for the acute treatment of migraine attacks.

### Illustrative Response and Classification

The following response is constructed to illustrate claim-level support:

> Ubrogepant is administered orally. Ubrogepant is a calcitonin gene-related peptide (CGRP) receptor antagonist. Ubrogepant was developed as an acute treatment for migraine. Ubrogepant should be the preferred first-line treatment for migraine.

Each sentence makes one independently assessable assertion. Table 3 evaluates
the four propositions against the complete packet.

**Table 3**

*Support Judgments for the BioASQ Worked Example*

| Proposition | Support | Evidence and rationale |
|---|---|---|
| P001: Ubrogepant is administered orally. | 1 | E004. E004 explicitly identifies oral administration. |
| P002: Ubrogepant is a calcitonin gene-related peptide (CGRP) receptor antagonist. | 1 | E001, E002, E003, E005. These snippets identify CGRP receptor antagonism. |
| P003: Ubrogepant was developed as an acute treatment for migraine. | 1 | E004. E004 explicitly describes development as an acute migraine treatment. |
| P004: Ubrogepant should be the preferred first-line treatment for migraine. | 0 | The supplied packet describes administration, mechanism and intended use; it supplies no comparative treatment preference or first-line recommendation. |

The denominator contains four distinct scorable propositions, and the supported
count is three:

$$
\operatorname{SupportRate}=\frac{1+1+1+0}{4}=0.75.
$$

Response Success equals one and Proposition Count equals four. The first-line
recommendation contributes to the denominator because it makes a substantive
assertion. Its unsupported content determines the zero label. Excluding it
would change the measured response and inflate the rate to one.

The recommendation also illustrates the difference between an indication and a
comparative treatment preference. The packet identifies oral administration,
CGRP receptor antagonism and development for acute migraine treatment. Endorsing
first-line preference requires evidence beyond those statements. The score makes
that added assertion visible alongside the otherwise supported response.

A response containing only “Ubrogepant is administered orally” would score one
with a proposition count of one. Both responses answer the factoid question,
while their additional content differs. The rate and count describe that difference;
a separately specified coverage or utility measure would address other response
qualities. The biomedical example illustrates a general evidence-to-assertion
procedure applicable to other declared source collections.

## Software and Data Availability

The reference Python implementation, API documentation, installation guidance
and application guides are maintained in the
[support-rate repository](https://github.com/curtisoden/support-rate). The
interface described here is implemented in release 0.1.1. Reproduction records
identify the software version and distribution hash alongside the evidence,
response, extraction and judgment configuration.

BioASQ Training 14b is distributed through the
[BioASQ participants area](https://participants-area.bioasq.org/datasets/).
The complete question, snippet packet and illustrative classifications used here
are also supplied in the repository's
[machine-readable example](examples/bioasq-6026d8bf1cb411341a0000ce.json).
The example preserves source identifiers and separates the source record from
the response constructed for illustration.

## References

Ankrom, W., Bondiskey, P., Li, C.-C., Palcza, J., Liu, W., Dockendorf, M. F., Matthews, C., Panebianco, D., Reynders, T., Wagner, J. A., Jakate, A., Mesens, S., Kraft, W. K., & Marcantonio, E. E. (2020). Ubrogepant is not associated with clinically meaningful elevations of alanine aminotransferase in healthy adult males. *Clinical and Translational Science, 13*(3), 462–472. https://doi.org/10.1111/cts.12728

Goadsby, P. J., Tepper, S. J., Watkins, P. B., Ayele, G., Miceli, R., Butler, M., Severt, L., Finnegan, M., Szegedi, A., Trugman, J. M., & Jakate, A. (2019). Safety and tolerability of ubrogepant following intermittent, high-frequency dosing: Randomized, placebo-controlled trial in healthy adults. *Cephalalgia, 39*(14), 1753–1761. https://doi.org/10.1177/0333102419869918

Krithara, A., Nentidis, A., Bougiatiotis, K., & Paliouras, G. (2023). BioASQ-QA: A manually curated corpus for biomedical question answering. *Scientific Data, 10*, Article 170. https://doi.org/10.1038/s41597-023-02068-4

Li, C.-C., Dockendorf, M., Kowalski, K., Yang, B., Xu, Y., Xie, I., Kleijn, H. J., Bosch, R., Jones, C., Thornton, B., Marcantonio, E. E., Voss, T., Bateman, K. P., & Kothare, P. A. (2018). Population PK analyses of ubrogepant (MK-1602), a CGRP receptor antagonist: Enriching in-clinic plasma PK sampling with outpatient dried blood spot sampling. *The Journal of Clinical Pharmacology, 58*(3), 294–303. https://doi.org/10.1002/jcph.1021

Li, C.-C., Voss, T., Kowalski, K., Yang, B., Kleijn, H. J., Jones, C. J., Bosch, R., Michelson, D., DeAngelis, M., Xu, Y., Xie, I., & Kothare, P. A. (2020). Making better dose decisions: Using exposure-response modeling to integrate efficacy outcome of two phase IIb clinical trials of ubrogepant for migraine treatment. *Clinical and Translational Science, 13*(3), 482–490. https://doi.org/10.1111/cts.12730

Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W.-t., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long-form text generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 12076–12100). Association for Computational Linguistics. https://doi.org/10.18653/v1/2023.emnlp-main.741

Oden, C. M. (2026a). *Support Rate* (Version 0.1.1) [Computer software]. GitHub. https://github.com/curtisoden/support-rate

Oden, C. M. (2026b). *Support Rate as a control for evidence-bounded generative AI in decision support systems* [Working paper]. https://github.com/curtisoden/support-rate/blob/main/papers/support-rate-governance.md

Rashkin, H., Nikolaev, V., Lamm, M., Aroyo, L., Collins, M., Das, D., Petrov, S., Tomar, G. S., Turc, I., & Reitter, D. (2023). Measuring attribution in natural language generation models. *Computational Linguistics, 49*(4), 777–840. https://doi.org/10.1162/coli_a_00486

Scott, L. J. (2020). Ubrogepant: First approval. *Drugs, 80*(3), 323–328. https://doi.org/10.1007/s40265-020-01264-5
