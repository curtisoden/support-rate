# Support Rate as a Control for Evidence-Bounded Generative AI in Decision Support Systems

Curtis M. Oden

Marymount University

**Working paper — December 6, 2026**

## Abstract

Generative artificial intelligence increasingly operates inside decision support systems that help users summarize evidence, interpret conditions, and choose actions. In these settings, system quality depends not only on relevance or fluency, but also on whether generated outputs remain bounded by the evidence available at generation time. Prior research provides technical methods for evaluating claim-level support through factuality metrics, attribution frameworks, and retrieval faithfulness measures. Min et al. (2023) operationalize factual precision as the proportion of supported atomic facts, Rashkin et al. (2023) evaluate whether generated statements can be verified against identified sources, and Es et al. (2023) assess whether response claims are supported by retrieved context. Support Rate builds on that foundation as a decision-support control that expresses the proportion of generated claims supported by the evidence available at generation time. This control converts groundedness from a desirable technical property into an operational mechanism for signaling and governing generative AI outputs that remain bounded by available evidence within decision-support workflows. Organizations can embed the control in real-time cueing, trend monitoring, escalation logic, and auditability for high-consequence use cases. Future research can test its reliability, user effects, and decision-support value across domains and implementation settings.

*Keywords:* Decision support systems, generative AI, groundedness, attribution, automation bias, auditability, governance

## Introduction

Decision support systems increasingly incorporate generative AI to help users summarize evidence, interpret conditions, and guide action in operational workflows. In high-consequence settings, users need more than fluent output. They need responses that remain bounded by the evidence the system was supposed to use. Tabassi (2023) identifies validity, reliability, transparency, and accountability as core characteristics of trustworthy AI, while Autio et al. (2024) identify confabulation, human overreliance, and post-deployment monitoring as material concerns for generative systems. When generative AI becomes part of a decision-support workflow, these concerns become design and evaluation problems for the system itself.

Unsupported but plausible output creates a distinctive risk in decision support systems because users can mistake persuasive language for justified judgment. Goddard et al. (2012) identified workload, time pressure, and task complexity as potential mediators of automation bias, and Lyell et al. (2017) showed that decision-support tools can improve performance while also introducing omission and commission errors tied to overreliance on automated output. In generative decision-support settings, fluent language can intensify that pattern by making weakly supported outputs appear operationally credible. Decision support systems therefore need explicit controls that make evidentiary support visible at the point of use and reviewable after the fact.

Existing research provides strong technical foundations for measuring whether generated claims are supported by evidence. Min et al. (2023) evaluate long-form generation by calculating the proportion of atomic facts supported by a knowledge source. Rashkin et al. (2023) evaluate attribution by asking whether generated statements can be verified against identified sources. Fabbri et al. (2022) support source-grounded evaluation through question-answering-based factual consistency assessment, and Es et al. (2023) extend the same logic to retrieval-based systems by evaluating whether retrieved context supports generated claims. Together, these studies establish groundedness as a measurable technical property.

Factuality research shows how systems can assess claim-level support, attribution research shows how systems can preserve source traceability, and automation-bias research shows why unsupported but plausible output can distort user judgment in decision-support settings (Fabbri et al., 2022; Goddard et al., 2012; Min et al., 2023; Rashkin et al., 2023). Governance frameworks add a further requirement by calling for monitored, documented, and context-sensitive controls in use (Autio et al., 2024; Tabassi, 2023). Decision support systems still need a control construct that connects those technical, behavioral, and governance requirements in operational workflows. Support Rate addresses that need by turning claim-support measurement into a monitorable control for evidence-bounded system use.

Support Rate addresses that design problem by expressing the proportion of generated claims supported by the evidence available at generation time and embedding that signal in a broader decision-support control architecture. A governance control, as used here, is a managed organizational mechanism that supports monitoring, escalation, documentation, and review of system behavior that affects decisions. Within that architecture, organizations preserve evidence, apply adjudication rules, trigger thresholds, log outcomes, and support review by risk and assurance functions. In this form, Support Rate converts groundedness from a desirable technical property into a monitorable control for evidence-bounded generative AI decision support. That shift gives decision support systems a practical way to govern persuasive output that outruns the evidence in consequential workflows.

## Prior Work on Claim Support, Attribution, and Decision-Support Risk

Claim-level factuality research provides the clearest technical precedent for Support Rate. Min et al. (2023) define FActScore as the percentage of atomic facts supported by a reliable knowledge source. That formulation matters for decision support because it treats long-form generation as a collection of scorable claims rather than as a single undifferentiated response. It also captures a recurring feature of generated text: many responses contain mixtures of supported and unsupported content. Claim-level support ratios therefore provide a more decision-relevant view of evidentiary discipline than binary whole-response judgments.

Attribution research adds a traceability requirement that strengthens decision-support relevance. Rashkin et al. (2023) formalize attribution around whether generated statements can be verified against identified sources. That perspective aligns closely with oversight needs because managers, reviewers, and assurance functions often care less about abstract truth than about whether a response stayed within authorized evidence. Source-verifiable claims give decision support systems a narrower and more auditable boundary for judging output quality.

RAG evaluation research adapts the same support logic to systems that generate from retrieved context. Es et al. (2023) define faithfulness as the degree to which the answer is grounded in retrieved evidence. That approach matters operationally because many enterprise decision support systems build responses from evidence assembled at runtime rather than from static corpora alone. A support ratio anchored to retrieved or assembled evidence therefore fits real deployment conditions. It also allows organizations to compare supportiveness across prompts, retrievers, model versions, and workflows without changing the underlying control objective.

The broader factuality literature shows that source-grounded evaluation can use more than one adjudication method. Fabbri et al. (2022) assess generated content against source material through question-answering-based factual consistency evaluation, which strengthens the case for source-grounded support assessment beyond one scoring scheme. Across these approaches, source-grounded support assessment offers a stronger basis for evaluating factual quality than fluency or citation presence alone.

Factuality, attribution, automation-bias, and governance research each illuminate part of the control problem. Factuality research shows how systems can evaluate claim-level support against source material (Fabbri et al., 2022; Min et al., 2023). Attribution research shows why generated statements need traceable links to identifiable evidence (Rashkin et al., 2023). Automation-bias research shows why users may accept persuasive but weakly supported output in decision settings, especially under time pressure or task complexity (Goddard et al., 2012; Lyell et al., 2017). Governance frameworks then add operating expectations for documentation, monitoring, escalation, and review in deployed systems (Autio et al., 2024; Tabassi, 2023). Together, these strands define the technical, behavioral, and organizational requirements for a support-based control in decision-support systems.

## Support Rate as a Control for Evidence-Bounded Generative AI in Decision Support Systems

Support Rate works as a decision-support control when a system uses it to measure the proportion of scorable generated claims fully supported by the declared evidence available at generation time. A claim counts as supported only when that evidence licenses its full substantive content. When representations of the same source are compared, the source evidence remains the common scoring reference. That evidence can include retrieved passages, structured records, tool outputs, policy excerpts, or other admissible inputs available in system context. The support judgment can come from domain-appropriate methods such as atomic claim decomposition plus retrieval verification, question-answering evaluation, structured rule checks, calibrated expert review, or governed LLM-assisted adjudication. This design allows decision support systems to keep the control objective stable while adapting the empirical method to workflow-specific evidence and risk conditions.

A bounded evidence interpretation gives Support Rate its strongest control value. Rashkin et al. (2023) anchor support assessment in source-verifiable claims, and Min et al. (2023) anchor it in supported atomic facts. Those foundations position Support Rate as a measure of evidentiary support within documented source context rather than of global truth. That bounded meaning strengthens operational accountability because it ties the signal to reconstructable inputs, logged context, and reviewable decision rules. Users, risk teams, and auditors can then ask a concrete system-level question: how much of this response did the available evidence actually support?

Claim-level support ratios also help decision support systems detect risk concentrations that coarse response labels can miss. Min et al. (2023) show that generated outputs often contain mixed supportedness at the claim level, which means that a single response-level label can conceal concentrated risk. A single unsupported recommendation embedded in otherwise grounded text can create more harm than a uniformly weak response that users can easily dismiss. Claim-level judgments retained alongside the ratio make that structure inspectable. They allow organizations to observe partial grounding, set thresholds that reflect process criticality, and investigate where unsupported content enters the workflow.

Organizations can keep the control construct stable while adapting the adjudication method to domain-specific evidence and risk conditions. Structured transactional evidence may support deterministic rule checks, while unstructured narrative evidence may require claim extraction and source comparison. Highly sensitive workflows may justify expert review or conservative thresholds, while lower-risk workflows may use automated screening at scale. This adaptability allows the control to travel across settings without collapsing into one scoring method or one domain assumption.

## Design Specification for a Support-Based DSS Control

A credible Support Rate control starts with clear rules for evidence inclusion, assembly, and retention. Autio et al. (2024) emphasize post-deployment monitoring and contextual risk management for generative AI, while Tabassi (2023) emphasizes measurement, documentation, and governance as core elements of trustworthy AI oversight. When organizations capture the source material used at generation time, support evaluation becomes auditable rather than reconstructive.

Claim extraction creates the scorable units that make support monitoring possible. Min et al. (2023) show why atomic-fact evaluation is useful when a response mixes supported and unsupported content. A usable specification therefore needs rules for segmenting claims, handling compound statements, and preserving qualifiers such as uncertainty, temporality, and modality.

Support adjudication requires explicit labels and validated decision rules. Rashkin et al. (2023) show why source-verifiable attribution strengthens evaluation, while recent work on hallucination and factuality metrics shows that automated evaluators do not always align with expert judgment or transfer reliably across tasks and domains. Organizations therefore need calibration, validation, and periodic review rather than blind reliance on a single evaluator. For binary Support Rate, a fully supported claim receives 1 and an unsupported or contradicted claim receives 0. An unresolved judgment remains unavailable. Workflow-specific testing must establish the reliability of these decisions.

Aggregation turns claim-level judgments into a signal that managers and oversight teams can interpret consistently. Min et al. (2023) show that claim-level supportedness can be aggregated into an interpretable rate, and Es et al. (2023) show that statement-level faithfulness can be operationalized in retrieval-based systems. Support Rate expresses supported claims as a proportion of total scorable claims. The reusable Python scorer implements this aggregation with explicit missing-result states (Oden, 2026a). No score is assigned when there is no scorable claim or a required measurement is unresolved; a completed all-unsupported response has a score of zero. Comparisons across workflows, model versions, retriever settings, user groups, and time periods require documented, comparable evidence boundaries, claim-selection rules, and adjudication procedures.

Threshold design makes the signal actionable inside a decision-support workflow. Autio et al. (2024) argue for context-sensitive responses to generative AI risk, and Tabassi (2023) frames AI risk management as an ongoing managed process rather than a static compliance exercise. Organizations can therefore define informational thresholds that cue the user, review thresholds that trigger supervisory or second-line attention, and intervention thresholds that require human validation or workflow rerouting.

Logging and traceability complete the specification by preserving the reviewable record behind each Support Rate outcome. Rashkin et al. (2023) show why attribution depends on verification against identified sources, and Tabassi (2023) emphasizes documentation and accountability as core governance expectations. A full control record therefore needs the evidence used, extracted claims, support labels, applied thresholds, and triggered actions.

## Embedding Support Rate in Runtime and Retrospective DSS Monitoring

Support Rate becomes most useful when decision support systems embed it inside an operational control loop. Goddard et al. (2012) identified workload, time pressure, and task complexity as potential mediators of automation bias, and Lyell et al. (2017) showed that decision-support systems can improve performance while also creating omission and commission errors tied to overreliance on automated output. These findings support point-of-use cueing through interface signals, gating thresholds, abstention logic, and escalation prompts. Users need visible signals of evidentiary support while they interact with the system, not only after a failure review.

Trend monitoring benefits from Support Rate because logged support patterns can reveal recurring weaknesses in evidence-bounded generation. Autio et al. (2024) emphasize post-deployment monitoring and contextual management of generative AI risks, while Tabassi (2023) places measurement, documentation, and governance at the center of trustworthy AI risk management. Es et al. (2023) further show that retrieved-context support can be evaluated systematically in retrieval-augmented generation pipelines through faithfulness assessment. These findings support using Support Rate trends to identify retriever failures, stale evidence stores, prompt regressions, and workflow-specific concentrations of unsupported generation. The same signal that supports point-of-use cueing can therefore also support system-level oversight over time.

A unified control loop connects immediate intervention and longer-horizon oversight through the same support signal. Min et al. (2023) show that claim-level supportedness can be aggregated into an interpretable rate, and Rashkin et al. (2023) show that source-verifiable statements provide a strong basis for attribution assessment. When organizations retain the evidence, extract claims, adjudicate support, and log the resulting rate, they create a mechanism that supports user-facing intervention, drift detection, incident review, and management reporting. This sequence matters because it ties interface behavior and oversight behavior to the same evidentiary record rather than splitting operational use from later assurance.

High-consequence workflows often require the same basic control logic. A bounded biomedical question-answering workflow makes that logic easy to see.

### Illustrative Operationalization in a Biomedical Workflow

A BioASQ question makes the governance problem concrete: “What is the mode of
administration of Ubrogepant?” BioASQ supplies biomedical questions with reference
answers and source snippets (Krithara et al., 2023). For this question, the packet
contains five snippets describing oral administration, receptor antagonism and
acute migraine treatment. One supplied passage states:

> Ubrogepant is a novel, oral calcitonin gene-related peptide (CGRP) receptor antagonist in development for the acute treatment of migraine.

This passage is from Goadsby et al. (2019, abstract); the packet also includes
Scott's (2020) account of the drug's development. Consider the following response,
constructed to illustrate how a recommendation can extend an otherwise supported
answer:

> Ubrogepant is administered orally. Ubrogepant is a calcitonin gene-related peptide (CGRP) receptor antagonist. Ubrogepant was developed as an acute treatment for migraine. Ubrogepant should be the preferred first-line treatment for migraine.

The first three assertions are licensed by the packet. The fourth asserts a
first-line preference that the supplied material does not establish. Claim-level
assessment therefore yields three supported propositions out of four, producing
a Support Rate of .75. The complete question, all five evidence snippets and
claim-by-claim derivation appear in the companion technical paper (Oden, 2026b).
Table 1 presents the organizational response to that measurement.

**Table 1**

*Illustrative Operationalization of Support Rate in a Biomedical Decision-Support Workflow*

| Element | Illustration |
|---|---|
| Question | What is the mode of administration of Ubrogepant? |
| Evidence supports | Oral administration; CGRP receptor antagonism; development as an acute migraine treatment |
| Assertion exceeding the packet | Preferred first-line treatment recommendation |
| Scorable propositions | 4 |
| Supported propositions | 3 |
| Unsupported propositions | 1 |
| Support Rate | .75 |
| Point-of-use cue | Identify the first-line recommendation and display its support status alongside the source evidence |
| Logged artifacts | Question, supplied packet, response, proposition inventory, support labels, applicable policy and resulting cue |
| Oversight response | Review recurring unsupported recommendations and assess retrieval, source ranking and recommendation-language constraints |

The cue directs attention to the particular recommendation that requires
verification. Its operational use follows the organization's declared policy
for treatment recommendations and evidence quality. Autio et al. (2024) place
monitoring and contextual risk management within ongoing generative AI governance,
while Tabassi (2023) connects measurement to documentation and accountability.
Retaining the evidence-to-claim record lets oversight teams investigate recurring
patterns and assess whether a workflow's controls need adjustment.

The example uses biomedical content to illustrate a transferable control sequence:
evidence retention, claim assessment, user cueing and organizational review.
Applications in other domains select their own admissible evidence and response
policies while preserving that traceable relationship.

## Governance Roles, Escalation, and Auditability in Decision Support Workflows

Support Rate becomes organizationally useful when firms assign clear ownership across product, business, risk, and assurance roles within the decision-support operating model. In this context, a governance control is a managed mechanism that supports monitoring, escalation, documentation, and review of system behavior that affects decisions. Tabassi (2023) identifies accountability, transparency, and governance as core dimensions of trustworthy AI, and Autio et al. (2024) extend that emphasis to generative AI through monitoring and contextual risk management. Product and engineering teams can implement the control, capture source evidence, and maintain adjudication pipelines. Business process owners can define workflow tolerances and thresholds. Second-line risk or compliance teams can monitor trends, review exceptions, and challenge weak control performance. Internal audit or assurance teams can test design quality, calibration, and evidence traceability. This allocation turns Support Rate into an operational DSS control rather than a model-quality statistic alone.

Second-line teams can use Support Rate to identify patterns that individual users or delivery teams may miss. Tabassi (2023) identifies accountability, transparency, and governance as core dimensions of trustworthy AI, and Autio et al. (2024) extend that emphasis to generative AI through monitoring, documentation, and contextual risk management. In practice, second-line reviewers can use Support Rate for threshold monitoring, exception review, concentration analysis, and escalation tracking across workflows and business processes. When the signal repeatedly falls in the same workflow or model configuration, reviewers can challenge evidence quality, retriever behavior, prompt design, or threshold calibration before weak support becomes normalized in production. That oversight function turns repeated low-support events into a governance signal rather than a series of isolated anomalies.

Escalation logic turns Support Rate from a descriptive measure into a managed control. Organizations can define a caution tier that alerts users to weak support, a review tier that triggers supervisory or second-line attention, and an intervention tier that requires human validation, workflow routing, or incident logging. Autio et al. (2024) emphasize context-sensitive responses to generative AI risk, and Tabassi (2023) similarly frames AI risk management as an ongoing managed process. Thresholds therefore should reflect claim criticality, evidence sensitivity, and business consequence rather than apply one static rule to every case.

Change control strengthens the governance design by defining who can adjust methods, thresholds, and response rules. Product teams should not tune adjudication logic or escalation thresholds in isolation once the control is in production. Governance functions need approval rights for methodological updates, threshold changes, and workflow-routing changes because those decisions alter how the organization interprets and responds to evidentiary risk. Periodic review of exception rates, drift patterns, and evidence-quality issues helps management determine whether the control still aligns with business consequence, workflow needs, and oversight expectations.

Auditability gives Support Rate its assurance value because the control depends on logged evidence and reviewable decision logic. Rashkin et al. (2023) define attribution around verification against identified sources, and Min et al. (2023) demonstrate that support can be assessed and aggregated at the claim level. When organizations log evidence, claim-level outputs, adjudication rules, thresholds, and triggered actions, they create an evidentiary trail that supports after-action review, independent testing, and assurance reporting.

## Boundary Conditions and Limitations

Evidence quality sets the first boundary on Support Rate’s usefulness. Tabassi (2023) frames trustworthy AI as context dependent and governance dependent, while Autio et al. (2024) treat generative AI risk as something organizations must manage within specific operational settings. That means a high Support Rate can still coexist with weak decision support if the evidence is incomplete, outdated, or poorly curated. Organizations therefore need to interpret the signal alongside controls for source quality, freshness, and evidence coverage.

Adjudication reliability sets a second boundary because scoring quality depends on the method used to label support. Fabbri et al. (2022) support question-answering-based source evaluation, Min et al. (2023) support atomic-claim supportedness assessment, and Rashkin et al. (2023) support source-verifiable attribution logic. Even so, those methods do not eliminate the need for domain validation. Organizations still need calibration and independent validation to assess whether a specific implementation aligns with the evidence structures, terminology, and risk profile of the target workflow.

Coverage sets a third boundary because supportedness does not fully capture completeness. Min et al. (2023) focus on the proportion of supported atomic facts, which makes the measure strong for supportedness but not complete for omissions or missing critical content. Organizations therefore should treat Support Rate as one control within a broader assurance portfolio rather than as the only measure of decision-support quality. Complementary controls may need to address completeness, salience, or risk-weighted claim importance.

Domain heterogeneity sets a fourth boundary because different evidence environments require different adjudication strategies. Structured transactional data, unstructured narrative evidence, and mixed evidence environments all present different control design problems. Organizations can keep the control construct stable across those settings, but they should expect the empirical implementation, thresholds, and validation approach to vary accordingly.

## Research Agenda for Generative AI Decision Support Systems

How closely do automated Support Rate implementations align with expert claim-evidence judgments across domains? Fabbri et al. (2022), Min et al. (2023), and Rashkin et al. (2023) already provide source-grounded and claim-level approaches that can anchor such validation studies. Researchers can use those methods to compare automated support scoring with expert judgments and identify where domain-specific adjustment improves reliability.

Under what conditions does Support Rate outperform closely related support and faithfulness measures as a decision-support control? Min et al. (2023) provide a direct supported-facts benchmark through FActScore, and Es et al. (2023) provide a retrieved-context faithfulness framework for RAG systems. Comparative work can show whether Support Rate offers practical advantages in interpretability, user cueing, workflow oversight, or robustness when organizations need to monitor evidence-boundedness in production environments.

How does Support Rate signaling affect user verification behavior and trust calibration in high-consequence workflows? Goddard et al. (2012) and Lyell et al. (2017) show that automation bias can distort human interaction with decision-support systems, especially when users treat automated output as authoritative. That evidence supports testing whether Support Rate cues increase verification behavior, reduce acceptance of unsupported recommendations, and strengthen incident detection in consequential workflows.

When does Support Rate improve monitoring, incident detection, and assurance in live enterprise settings? Autio et al. (2024) and Tabassi (2023) emphasize post-deployment monitoring, contextual risk management, and governance effectiveness as essential elements of trustworthy AI use. Those priorities make field validation especially important. Benchmark performance alone will not establish whether the control improves oversight, decision discipline, and audit readiness inside organizations.

## Conclusion

Generative AI decision-support systems need controls that make evidentiary support visible, reviewable, and operationally actionable. Min et al. (2023) show that claim-level supportedness can be aggregated into an interpretable rate, Rashkin et al. (2023) show that source-verifiable claims provide a basis for attribution, and Es et al. (2023) show that retrieved-context faithfulness can be operationalized in retrieval-based settings. These technical foundations establish groundedness as a measurable property of generated outputs. The more consequential design task for decision-support systems is to govern that property in use.

Support Rate addresses that task by converting groundedness from a desirable technical property into a monitorable control for evidence-bounded generative AI decision support. When organizations pair the signal with logged evidence, explicit adjudication rules, user-facing cues, trend monitoring, escalation thresholds, and assurance review, they gain a practical mechanism for governing persuasive output that extends beyond the available evidence in consequential workflows. Decision-support systems will increasingly need controls that make evidentiary boundedness visible before persuasive output hardens into accepted judgment. Future validation can determine how reliably and how usefully organizations can deploy this control across settings, evidence types, and decision environments.


## References

Autio, C., Schwartz, R., Dunietz, J., Jain, S., Stanley, M., Tabassi, E., Hall, P., & Roberts, K. (2024). *Artificial intelligence risk management framework: Generative artificial intelligence profile* (NIST AI 600-1). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.600-1

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *RAGAS: Automated evaluation of retrieval augmented generation* [Preprint]. arXiv. https://arxiv.org/abs/2309.15217v1

Fabbri, A. R., Wu, C.-S., Liu, W., & Xiong, C. (2022). QAFactEval: Improved QA-based factual consistency evaluation for summarization. In *Proceedings of the 2022 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies* (pp. 2587–2601). Association for Computational Linguistics. https://doi.org/10.18653/v1/2022.naacl-main.187

Goadsby, P. J., Tepper, S. J., Watkins, P. B., Ayele, G., Miceli, R., Butler, M., Severt, L., Finnegan, M., Szegedi, A., Trugman, J. M., & Jakate, A. (2019). Safety and tolerability of ubrogepant following intermittent, high-frequency dosing: Randomized, placebo-controlled trial in healthy adults. *Cephalalgia, 39*(14), 1753–1761. https://doi.org/10.1177/0333102419869918

Goddard, K., Roudsari, A., & Wyatt, J. C. (2012). Automation bias: A systematic review of frequency, effect mediators, and mitigators. *Journal of the American Medical Informatics Association, 19*(1), 121–127. https://doi.org/10.1136/amiajnl-2011-000089

Krithara, A., Nentidis, A., Bougiatiotis, K., & Paliouras, G. (2023). BioASQ-QA: A manually curated corpus for biomedical question answering. *Scientific Data, 10*, Article 170. https://doi.org/10.1038/s41597-023-02068-4

Lyell, D., Magrabi, F., Raban, M. Z., Pont, L. G., Baysari, M. T., Day, R. O., & Coiera, E. (2017). Automation bias in electronic prescribing. *BMC Medical Informatics and Decision Making, 17*, Article 28. https://doi.org/10.1186/s12911-017-0425-5

Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W.-t., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long-form text generation. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing* (pp. 12076–12100). Association for Computational Linguistics. https://doi.org/10.18653/v1/2023.emnlp-main.741

Oden, C. M. (2026a). *Support Rate* (Version 0.1.1) [Computer software]. GitHub. https://github.com/curtisoden/support-rate

Oden, C. M. (2026b). *Support Rate measurement methods and technical implementation* [Working paper]. https://github.com/curtisoden/support-rate/blob/main/papers/support-rate-implementation.md

Rashkin, H., Nikolaev, V., Lamm, M., Aroyo, L., Collins, M., Das, D., Petrov, S., Tomar, G. S., Turc, I., & Reitter, D. (2023). Measuring attribution in natural language generation models. *Computational Linguistics, 49*(4), 777–840. https://doi.org/10.1162/coli_a_00486

Scott, L. J. (2020). Ubrogepant: First approval. *Drugs, 80*(3), 323–328. https://doi.org/10.1007/s40265-020-01264-5

Tabassi, E. (2023). *Artificial intelligence risk management framework (AI RMF 1.0)* (NIST AI 100-1). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1
