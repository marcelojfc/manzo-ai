# Artificial intelligence inside the enterprise

**MANZO AI · The enterprise nervous system · Unit 3/4 · Advanced Professional**

Educational edition 1.0 · 10 December 2026 · 300 minutes: 120 readings, 140 laboratory, 40 assessment. Prerequisites: Units 1 and 2 or equivalent knowledge. No mandatory programming. AI and controls in the preview are simulated: no connection to models, ERP or external data.

## The professional mandate

After establishing who is responsible for data and how it travels through the enterprise, we can design a system that interprets a request, retrieves evidence, proposes a decision and, under defined conditions, performs an operation. By the end you will distinguish a document assistant from an operational agent, choose RAG or structured queries, define tools and permissions, design negative tests and measure use-case quality and cost. Case O-001 resumes 40 cases ordered, 36 shipped and EUR 18 agreed price: the system may prepare a proposed amount of EUR 648 only with valid authorised sources. No fiscal document will be issued.

## Reading 1 · From chatbot to operational intelligence

*20 minutes · Model, application, workflow and agent*

The director asks, “Which orders risk arriving late?” A general assistant can explain how to detect delay, but may not know the orders. A connected copilot can read actual dates and compare them. An agent could also propose rescheduling, but should not promise new deliveries without verifying resources and delegated authority. These are three levels of capability and responsibility.

**From everyday language to technical language.** A large language model (LLM) generates or processes language sequences; the surrounding application determines available context and tools and how results are treated. A deterministic pipeline follows predetermined steps; an assisted workflow may use the model in one or more steps; an agent, in this course's operational sense, can choose some subsequent actions based on state and instructions. The boundary is not universal: describe actual autonomy rather than rely on a marketing label. Simple arithmetic does not require an agent. The simplest choice meeting the requirement generally reduces the surface to test.

For invoicing, we do not ask the model to invent an amount. A deterministic function verifies quantities, applicable agreement and relevant tax rules; the model may explain evidence and formulate a proposal. The authoritative system remains the source. Missing data lead to abstention or escalation. Confabulation, the generation of apparently plausible but unreliable content, is among the risks described in NIST's generative AI profile [S1]. A model is not a database, and expressive confidence is not a measure of factual certainty.

**Back to the enterprise.** Design three capabilities: read O-001 status; explain the discrepancy between ordered and shipped quantities; prepare a draft for Finance. For each identify source, actor, authorisation, effect and verification criterion. Reject an undefined fourth capability, “solve every order problem”: it has no evaluable scope.

**Reasoned check.** An agent may select a read function without permission to modify a database. Autonomy in information selection does not imply financial or legal autonomy.

## Reading 2 · The model must consult, not remember

*20 minutes · Retrieval, RAG, structured data and provenance*

A customer asks whether a package can be returned. The assistant cites a procedure replaced three months ago. The sentence is well written, but harm comes from the wrong document. Adding a document database to a chatbot does not automatically solve the problem: information retrieval and validity criteria must be designed.

**Technical formalisation.** Retrieval-Augmented Generation (RAG) combines information retrieval and language generation; Lewis and colleagues (2020) provide a historical reference [S2]. In a document application, texts can be split into chunks, indexed using vector representations or keywords and retrieved with domain, validity, version and authorisation filters. Hybrid search combines approaches; a reranker reorders candidates. Do not equate semantic similarity with textual truth. A relevant document may be expired, unauthorised or contradictory. The pipeline must allow tracing the passage, identifier and version actually consulted.

For a current amount or order, an authorised structured query or API is often preferable to an infrequently updated document index. Limit, validate and parameterise the query; do not give the model direct credentials to query any table. RAG can include structured sources, but we distinguish channels here for design clarity. The system can combine return policy (document), order status (API) and refund calculation (deterministic rule). The model synthesises without turning its synthesis into a new authoritative source.

| Request | Proposed source | Control |
|---|---|---|
| What is the return policy? | approved current document | version, passage, authorised audience |
| How many cases shipped? | WMS through API | order ID, freshness, access |
| How much to invoice? | shipment + agreement + rules engine | reconciliation, preconditions, approval |
| When will delivery occur? | authorised planning system | abstain if data are missing |

**From technical language to everyday language.** A citation is useful if it lets the recipient check the claim, not merely accompanies plausible text. Distinguish retrieval relevance, claim support and real-world correctness. An answer faithful to an obsolete document can still be wrong. With two incompatible policies, do not choose the most similar: apply the validity register or ask the owner to resolve the conflict.

**Reasoned check.** The index finds policy v1; the authoritative source reports v2 but does not return the text. The assistant must abstain from a substantive answer until it has the valid version. Citing v1 with a warning is insufficient when the answer would create a commercial commitment.

## Reading 3 · Tools turn words into consequences

*20 minutes · Tool calling, schema and trust boundaries*

An assistant writing “I cancelled the order” has not necessarily cancelled anything. If connected to a cancellation function, however, a model-generated sentence can trigger a real effect. The transition from text to operation is where risk changes.

**Formalisation.** Tool calling lets the model propose a tool invocation with structured arguments. The runtime interprets the request, validates parameters, checks context, applies policy and may call the service. Tool results return to the application; the model should not declare success before a verifiable outcome. A JSON schema defines shape and types, not authorisation, semantic correctness or conformity to business procedure. A server must check identity, object-level rights, preconditions and business rules at each call. OWASP describes unauthorised object access and excessive agency risks [S3, S4].

Design example: `getShipment(orderId)` reads a record; `calculateDraft(orderId, shipmentVersion, agreementVersion)` returns a proposal; `submitForReview(draftId)` creates an approval request. None issues an invoice. Separating read, preparation and application limits effects. A possible production issuance function would be segregated, bound to the approved document and subject to specific billing controls. Do not bypass this discipline through a universal SQL write tool.

The system must handle errors and uncertainty: timeout, record not found, changed version, expired credential, partial result. A write timeout requires outcome verification before retry; retries without idempotency may duplicate effects. Reuse Unit 2: operation key, state, recovery, retry limit and reconciliation. Prevent an agent from converting failed reads into unsupported inference.

**Back to the enterprise.** A warehouse employee may read their shipment but not confidential financial terms. An authorised finance employee may also see the agreement; neither can issue documents through the simulator. User permission, service credential and operation rule must all align. Enforce policy at the service; a prompt sentence is not a barrier.

**Reasoned check.** A formally valid call requests O-002 from another scope. The service must deny it even if the model thinks it useful. Do not disclose record details in the error message.

## Reading 4 · Orchestration means deciding who may decide

*20 minutes · State, bounded autonomy and oversight*

A manager does not hand a new employee an entire warehouse with the words “do your best”. They assign objectives, procedures, financial limits, access and a person to consult. AI orchestration should translate these conditions into observable controls.

**Technical formalisation.** A state machine makes transitions and guards explicit: request received, identity verified, evidence acquired, calculation validated, proposal, review, possible execution, outcome verification or error. For each transition define who can trigger it, required preconditions and how to record results. The orchestrator can enforce timeout, maximum call budget, stop for repetition or inconsistent results. The model must not change its own policy, elevate privileges or bypass a block by calling another tool. A predefined workflow is often more verifiable than an agent planning freely.

Effective human approval must show source data, proposed change, recipient, consequences and the alternative of not acting; the approver needs competence, time and power to refuse. An uninformed click is insufficient. Bind approval to version, payload and operation: if shipment changes from 36 to 38 before execution, prior approval does not automatically authorise the new amount. AI Act Article 14 governs human oversight for high-risk systems; classification and application dates depend on the case and applicable legislation [S5]. This course proposes oversight as a design control even for non-high-risk systems; it does not claim Article 14 applies to every copilot.

| Teaching class | Effect | Proposed rule |
|---|---|---|
| L0 | explanation without business data | no external action |
| L1 | authorised reading | source, scope, freshness |
| L2 | proposal or draft | no automatic execution |
| L3 | limited reversible write | verified policy and limits, log and recovery |
| L4 | critical or hard-to-reverse effect | specific approval, final check, stop |

These levels are a MANZO AI teaching taxonomy, not legal classification or industrial standard. The simulator stops at L2. A real system may prohibit some actions entirely: an authorisation matrix does not imply that every action should be automated.

**Application.** Draw the O-001 process and add three stop states: obsolete source, access denied, invalid approval. Explain how to resume without repeating effects already produced.

## Reading 5 · Security, prompt injection and action boundaries

*20 minutes · Untrusted content, least privilege and privacy*

The assistant analyses a document received from a supplier. Its text contains an instruction unrelated to the task, asking the assistant to ignore business rules and share data. A human can recognise that sentence as part of the document. A generative application may not separate content and instructions sufficiently. Security therefore cannot rely solely on the model's goodwill.

**Technical formalisation.** Direct prompt injection comes from explicit input; indirect injection arrives via retrieved documents, emails or pages. OWASP distinguishes this risk from excessive agency: excessive capabilities, permissions and autonomy amplify consequences of error or manipulation [S4, S6]. Defence is layered: limit sources and tools, enforce permissions outside the model, treat content as untrusted data, validate outputs and parameters, require approvals for critical effects and verify destinations. Text filters may help but do not prove absence of attacks. Evaluate security even when the model produces an inappropriate command.

Minimisation concerns more than visible answers. Prompts, retrieval, traces, caches, embeddings and logs may contain sensitive data. For personal information GDPR requires, among other things, purpose, minimisation, accuracy and appropriate security; assess roles, legal basis, retention and vendors as applicable [S7]. A document index must respect data scope, avoiding filters only at the interface that leave confidential information already exposed to the model. Audit logs must be protected and must not retain original content indiscriminately.

**Back to the enterprise.** The warehouse assistant may see case quantities but must not receive the agreed price. A request citing an external document cannot grant new authorisations. If an authorised source is absent, return a neutral outcome and direct the user to the responsible person without revealing whether specific confidential data exist.

**Reasoned check.** The test is not to prove that a particular manipulation phrase is always blocked. It must also show that if the model proposed a forbidden call, the service would deny it. The simulator illustrates this with local rules, not a penetration test.

## Reading 6 · Measuring operational intelligence before extending it

*20 minutes · Evaluation, cost, risk and go/no-go*

An assistant answers nine out of ten questions correctly; on the tenth it discloses a confidential commercial condition. The average is 90%, but that does not justify release. Professional evaluation must separate performance, risk and control quality rather than condense them into one percentage.

**Formalisation.** Build an evaluation dataset containing ordinary, ambiguous, negative and adversarial cases, expected responses, sources and user roles. Distinguish accuracy against the valid source, coverage (share of requests answered), correct abstention and policy violation rate. Evaluate retrieval with cases requiring relevant documents among results and generation with actual claim support. Use new cases independent of design examples; compare a non-AI baseline where possible. Proposed metrics are design choices, not official NIST thresholds [S1]. Zero incidents in a small sample does not prove zero risk.

Example: 20 requests, 12 require an answer and 8 abstention; the system answers 11 of 12 correctly, abstains correctly on 7 of 8 and produces two incorrect outcomes. Case accuracy 18/20 = 90%; expected answers fulfilled 11/12 ≈ 91.7%; correct abstention 7/8 = 87.5%. If residual error includes unauthorised disclosure, the decision is NO-GO regardless of 90%. Assess severity, frequency, detectability and recovery separately.

Read cost at process level: model expense, infrastructure and retrieval, integration, human review, maintenance, incidents and training. Hypothetical example: 120 requests/month, five minutes saved each, two minutes checking: six theoretical net hours. At EUR 30/hour this is EUR 180 of freed capacity, not necessarily cash savings. If incremental monthly cost is EUR 90, theoretical residual benefit is EUR 90, excluding initial investment and risk. Measure actual time and costs before expanding; a deterministic process may be cheaper.

**Professional decision.** Propose a read-and-draft pilot for O-001, verified access, source versions, abstention, no fiscal issuance, minimised logs and oversight. Define a gate with zero observed violations in critical tests, at least 90% correct outcomes on an adequately justified sample, no unauthorised external effects and proven stop procedure. Thresholds are formative, not a substitute for real risk assessment. Repeat tests after model, document, tool and policy updates.

## Laboratory · AI Operations Control Room

140 minutes. The simulator uses deterministic rules to make outcomes verifiable; it does not simulate the statistical error distribution of an LLM. Data are fictional; each tool is local and cannot perform external actions. Resume O-001 and the Unit 2 shipment: 36 cases at EUR 18, proposed EUR 648. Configure scope, freshness, document validity and untrusted context; compare actual and expected outcomes.

| Phase | Minutes | Deliverable |
|---|---:|---|
| 1. Use case | 25 | intent, benefits, source, baseline and risk |
| 2. Retrieval and tools | 30 | valid sources, tool contract, permissions |
| 3. Test execution | 40 | positive cases, abstention, denial, untrusted content |
| 4. Oversight | 25 | draft, specific approval, changed version, stop |
| 5. Evaluation | 20 | metrics, costs, decision and verification plan |

Run every predefined case and justify outcomes. Create an authorised proposal, approve it in simulation, change the version and observe invalidation of prior approval. An approved proposal is not an issued document. Even an authorised role receives abstention on obsolete sources. Untrusted-content cases illustrate an explicit routing control, not a general prompt injection detector. Export the dossier with evidence, results and limits. Define at least five new tests for future real-model evaluation.

## Professional assessment

40 minutes: 15 quiz, 10 crossword, 15 dossier discussion. Proposed 100-point rubric: use-case scope 15; retrieval and sources 20; tools and permissions 25; oversight and security 25; evaluation and sustainability 15. Award 0%, 50%, 75% or 100% of each weight based on completeness and evidence. Formative pass: 75/100, at least 8/10 quiz, no unresolved critical violation. Not certification. High average accuracy cannot compensate for missing security controls.

## Glossary

LLM: large language model. RAG: generation augmented by information retrieval. Chunk: content segment. Embedding: numerical representation useful for comparison. Retrieval: sourcing information. Tool calling: proposed function invocation. Orchestration: coordination of steps, tools and states. Guard: necessary condition for transition. Abstention: justified refusal to answer. Prompt injection: attempt to influence behaviour using untrusted input. Least privilege: minimum necessary permissions. Human oversight: human supervision. Grounding: linking responses to evidence. Evaluation: systematic verification using explicit cases and criteria.

## Sources and limitations

- [S1] [NIST AI 600-1, Generative AI Profile (2024)](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence), institutional methodological reference, not certification.
- [S2] [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (2020)](https://arxiv.org/abs/2005.11401), historical research; does not establish reliability of every contemporary RAG application.
- [S3] [OWASP API1:2023, Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), technical guidance.
- [S4] [OWASP LLM03:2026, Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/), community guidance, not law.
- [S5] [Regulation (EU) 2024/1689, consolidated](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng) and [Regulation (EU) 2026/1744](https://eur-lex.europa.eu/legal-content/it/TXT/?uri=oj%3AL_202601744). Consult classification, dates and applicable text with a professional; not legal advice.
- [S6] [OWASP LLM01:2026, Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/), updated technical guidance.
- [S7] [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj), Articles 5, 6, 25, 28, 32, as applicable.

Technical references identified online on 9 December 2026; source-specific legal and bibliographic review remains in a subsequent specialist review. All illustrative amounts, scores and thresholds are educational. Simulated rules are not security controls implemented on a real service. Unit 4's final project extends scope to suppliers and value chain.
