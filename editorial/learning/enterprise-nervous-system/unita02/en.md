# The speed of data

**MANZO AI · The enterprise nervous system · Unit 2/4 · Advanced Professional**

Educational edition 1.0 · 10 December 2026 · 300 minutes: 120 readings, 140 laboratory, 40 assessment. Prerequisite: Unit 1 or equivalent process mapping and data responsibility skills. No programming required. Diagrams, thresholds and the distributor scenario are educational models, not universal prescriptions.

## The professional mandate

An enterprise must know not only what happened but when it can know it and which decisions are still valid. By the end you should distinguish synchronous and asynchronous exchange, read an interface contract, design event delivery with duplicate controls, measure end-to-end freshness, simulate an incident and justify an architectural choice. The Unit 1 dossier provides the baseline: orders, shipments and invoices have distinct authoritative sources. Integration does not arbitrarily change these responsibilities.

## Reading 1 · Time changes the meaning of data

*20 minutes · Freshness, latency and consistency*

At 10:00 the sales manager sees four available cases. At 10:01 they promise them to a customer. The warehouse had already committed them at 09:58, but the sales application receives updates only hourly. Nobody altered the figures: the decision relied on a representation of the past. The problem of data authority from Unit 1 now acquires a temporal dimension.

**From everyday language to technical language.** Distinguish event time (when the fact occurs), processing time (when the system handles it), ingestion time (when it enters the receiving system) and observation time (when it is consulted). Propagation latency can be measured as the difference between when data becomes available to the recipient and the event time. The age of the information consulted is instead the time elapsed from the relevant event or version to the reading. These indicators differ: a promptly updated replica might receive no further events for hours. Heartbeats, watermarks or periodic source health checks may help distinguish legitimate absence of events from a broken integration.

“Real time” is too vague for a specification. Confirming stock allocation may require a synchronous check before promising the product; a monthly report may tolerate daily updates. Define a freshness window for the specific decision, considering the consequences of obsolete data. Eventual consistency allows copies and projections to converge in the absence of new changes under the system's assumptions; it does not by itself guarantee a maximum delay. Do not use a replica's value to authorise a critical operation when its currency has not been demonstrated.

**Back to the enterprise.** The Unit 1 distributor keeps 40 ordered and 36 delivered cases as distinct events. If the warehouse publishes shipment after two minutes and Finance receives it three minutes later, the update takes five minutes. If an invoice can be issued in the meantime, the appropriate rule is not “update more frequently” but prohibit issuance until a confirmed, reconciled shipment exists. This is a business precondition, not a cosmetic speed improvement.

**Reasoned check.** A system responds in 50 milliseconds with two-hour-old stock figures. It is fast but not necessarily suitable for the decision. Identify the timestamp required, acceptable threshold and action beyond that threshold.

## Reading 2 · APIs as contracts between responsibilities

*20 minutes · HTTP, contracts and authorisation*

When Sales phones the warehouse to ask about availability, it is not merely communicating: it is asking an authorised organisational function to expose information. An API transfers this relationship into software. It is not a rule-free pipe; it is an interface with declared operations and conditions.

**Formalisation.** An HTTP API may define a read operation `GET /orders/O-001`, a create operation, parameters, response schema, errors and authentication requirements. OpenAPI is a specification for describing such interfaces [S1]; its document does not guarantee implementation conformance. The contract must also describe units, meaning, identifiers, required fields, versioning, operation effects and error cases. HTTP `200` does not prove semantic correctness. A timeout does not prove that a write did not happen.

| Contract field | Design example |
|---|---|
| Identifier | orderId: O-001, stable across systems |
| Quantity | shippedCases, non-negative integer, cases |
| Version | shipmentVersion, progressive within shipment domain |
| Event and update | UTC timestamp and declared semantics |
| Access | only an authorised operator for this specific order |
| Error | invalid state, missing record, denied access, unavailable service |

**From technical language to everyday language.** Authentication identifies who enters the warehouse; authorisation determines which shelves they can access and what they can do. A role is insufficient: even a salesperson authorised to see orders must be restricted to orders within their scope. OWASP describes object-level authorisation risks [S2]. Checks must occur in the service controlling the data, not merely by hiding buttons. Protect credentials server-side, minimise returned fields and set log retention periods.

HTTP distinguishes the semantics of idempotent methods: the intended effect on the server of identical repeated requests is that of one request [S3]. A POST create operation is not automatically idempotent; an operation identity may make repetition safe if the service enforces uniqueness and checks payload consistency. Do not assume a client-invented header guarantees this property. The contract must specify what happens when the same key is reused with different content.

**Application.** Draft a contract for retrieving shipment O-001. Define three error responses and check that quantity is not interpreted as individual pieces. Design a negative test: an authenticated user without permission to see O-002 receives none of its data.

## Reading 3 · When an enterprise communicates through events

*20 minutes · Synchronous systems, asynchronous systems and pattern choice*

A telephone call asks for an immediate response; a notification communicates that something happened. If the warehouse must confirm before allocating stock, an operational response consistent with the reservation is needed. If it must inform Finance and Analytics that a shipment has left, those departments need not be available at the same instant. Architecture reflects this distinction.

**Technical formalisation.** A synchronous request ties the caller to receiver availability and response time. An event describes a fact that occurred; a command requests an action that can succeed or fail. A queue transfers work to consumers; a broker may distribute events to multiple subscribers. A webhook is a notification sent to an endpoint, not a guarantee of delivery or authenticity. Patterns are not interchangeable without studying constraints. CloudEvents specifies a common event description format and identifies an event through the source and ID pair [S4]. It does not impose delivery semantics or replace the domain contract.

Architectural decisions should begin with process preconditions. To promise quantities, use an atomic reservation in the responsible system; a GET followed by a separate write may suffer a race condition. To communicate confirmed shipment, use an event with `source`, `id`, type, order identifier, version and quantity. Avoid publishing unnecessary personal data. An invoice may be prepared asynchronously, but issuing it still requires controls consistent with the process.

| Choice | Strength | Limitation to govern |
|---|---|---|
| Periodic batch | simplicity and predictable cost | staleness interval and reconciliation |
| Synchronous API | answer needed for decision | availability dependency, timeout |
| Asynchronous events | temporal decoupling | duplicates, order, delay and recovery |

**Back to the enterprise.** The director demands immediate updates for everything. Counterproposal: synchronous allocation for stock commitments, asynchronous event for shipment and reporting, daily updates for non-critical historical analysis. Justify the cost of each choice, document residual risk and identify an alternative if the service is unavailable. Do not promise perfect synchronisation.

**Reasoned check.** An automated email says the shipment has left, but the application is unavailable. The email is not the authoritative source. Verify the recorded event, preserve the notification separately and establish a recovery procedure.

## Reading 4 · The second time must not produce a second invoice

*20 minutes · Idempotency, retries, outbox and reconciliation*

The warehouse system sends “36 cases shipped”. Finance records the notification, but acknowledgement is lost. The warehouse retries. If Finance interprets the new arrival as a second shipment, the process may generate a duplicate invoice. The retry intended to make the service reliable has amplified the problem.

**From everyday language to technical language.** With at-least-once delivery a message may arrive multiple times. To neutralise a duplicate, the consumer retains a unique event key, checks content identity and records processing and application effect atomically when possible. A technical event key alone cannot prevent two invoices for the same order if distinct events request the same action: a business-operation uniqueness constraint is also needed, for example shipment plus document type. Do not claim that a broker guarantees exactly-once for every external effect. Define what counts as an effect and the transactional boundary.

Another risk: the warehouse saves a shipment to the database but crashes before publishing the event. A transactional outbox stores the data and event to publish in the same local transaction; a separate process forwards committed events. Forwarding can still duplicate them, so the consumer must be prepared [S5]. This is not a global transaction and does not eliminate reconciliation. If a message arrives out of order, use a domain-specific version: an older event must not overwrite a newer projection. A version gap may require replay or recovery from the source, not a blind update.

| Incident | Design control | Expected evidence |
|---|---|---|
| Timeout | bounded retries with backoff and jitter; check result | same operation ID, no double effect |
| Duplicate | deduplication and business constraint | discard log, unchanged total |
| Out of order | version and gap check | non-regressing projection |
| Lost or unpublished event | outbox, alert, reconciliation | discrepancy detected and recovered |
| Permanent error | quarantine or dead-letter queue, intervention | owner, cause and recovery recorded |

**Back to the enterprise.** For shipment S-001 the consumer receives E-1 twice; expected amount remains 36 × 18 = EUR 648. A second version confirms 38 cases: the system may update an authorised projection, but if an invoice was issued, a governed correction is necessary, not silent rewriting of history. The laboratory uses a pre-invoice projection, not a real tax system.

**Reasoned check.** Before replaying a production event, determine whether the effect already exists and whether replay may send communications or move money. Define a test environment and approval procedure.

## Reading 5 · Measuring the service, not just the server

*20 minutes · SLI, SLO and observability*

The server responds, the dashboard is green and the customer is still awaiting confirmation. Infrastructure health is not process health. A report showing only CPU and memory cannot reveal whether an order reached Finance. The manager must define an indicator understandable by the function responsible for results.

**Formalisation.** A service level indicator (SLI) is a measure of service; a service level objective (SLO) fixes a target, population and observation window. An SLA instead is an agreement with conditions and possible contractual consequences; it is not synonymous with SLO. Teaching example: at least 99% of confirmed shipments become available to the recipient within 120 seconds in a month, counting those not received by the deadline as failures. Do not measure only arrived events: that introduces survivorship bias. Late data must be accounted for under an explicit policy [S6].

Out of 200 events, 194 within threshold yield 97%: they fail the 99% target, which allows at most two failures. The error budget is exhausted and exceeded by four events. A percentile summarises a distribution: under nearest rank, p95 is the value at position ceil(0.95 × n) of the sorted series. With only five samples it equals the maximum; it is not a robust estimate of the tail of a production distribution. Do not confuse latency percentiles calculated only on successes with the completeness indicator.

OpenTelemetry describes tools and conventions for collecting traces, metrics and logs [S7]. A log records an observed fact, a metric aggregates measures, and a trace links operations contributing to a request. In a distributed process preserve correlation IDs and event references; avoid logging entire invoices or access tokens for convenience. Control clocks, sampling, log access and retention. Monitoring supports decisions: who receives the alert? How quickly must it be investigated? Who may stop the flow?

**Application.** Construct an SLI for ten shipments with known latency and two not received by the threshold. If nine of the ten are on time, the result is 9/12 = 75%, not 90%. Document denominator origin and window. For latency of received shipments alone explicitly indicate the population. Service quality needs both perspectives.

## Reading 6 · Designing flow continuity

*20 minutes · Architecture, security and migration*

Peak Christmas trading is not the time to discover two systems interpret returns differently. The integration project must account for transition and return to an operable condition. A migration is not successful merely because data crossed the API.

**Technical formalisation.** An Architecture Decision Record (ADR) preserves context, decision, alternatives, constraints and consequences. The data contract requires schema tests, semantic rules, compatible versioning or a migration plan for breaking changes. To reduce risk use synthetic data, integration tests, parallel operation without duplicated effects, independent reconciliation and stop criteria. A canary exposes a limited share of traffic if architecture permits; rolling back a release does not automatically undo writes, payments or issued documents. Compensations must follow authorised business rules.

Security is a design concern: service-to-service authentication, granular authorisation, encryption in transit, credential management, input validation and dependency management. A system accepting events from any sender is not reliable just because IDs are unique. Test controls at the boundary executing the operation [S2]. Defining RTO (recovery time objective) and RPO (tolerable data loss expressed in time) for each service is a decision to share with business; a backup does not automatically guarantee them.

**Professional decision.** For the distributor select one pilot process: acquire shipments without automatically issuing invoices. Define a timeliness threshold, duplicate/version controls, daily comparison with WMS and manual emergency procedure. Promotion to production requires evidence, approval and explicit responsibilities. An AI agent must not attempt to correct a technical discrepancy on its own: Unit 3 begins at this boundary.

**Reasoned check.** If the pilot meets speed requirements but generates two effects per event, the result is NO-GO. Security and correctness cannot be compensated by high performance.

## Laboratory · Integration Control Room

140 minutes. All data are simulated. Resume order O-001 and shipment S-001 from the previous dossier. Start with a projection of 36 cases at EUR 18 (EUR 648), with no invoice issued. The simulator reproduces a consumer with local state, not a real queue.

| Phase | Minutes | Deliverable |
|---|---:|---|
| 1. Contract | 25 | schema, semantics, identity, errors and permissions |
| 2. Flow choice | 25 | batch/API/event matrix and ADR |
| 3. Incidents | 40 | normal sequence, duplicate, conflict, late event, gap and recovery |
| 4. Measurement | 30 | SLI and SLO, counts, denominator, action |
| 5. Release | 20 | stop, recovery, owner and decision |

The interactive laboratory applies progressively numbered versions of the same shipment. Duplicate events do not change state; an ID reused with different content is rejected; an older event is ignored; a gap is suspended until recovery. Explicit recovery from the simulated source must not be confused with indiscriminate replay. Repeat at least two sequences and record outcomes, state and amount. The SLI module calculates only the observed share of events within threshold, not an availability promise. Propose also how to demonstrate denominator completeness in a real enterprise.

## Professional assessment

40 minutes: 15 quiz, 10 crossword, 15 dossier discussion. Proposed 100-point rubric: semantic contract 20; architectural choice 20; incident handling and reconciliation 25; measurement and observability 20; decision and release plan 15. For each criterion award 0% (absent), 50% (partial), 75% (justified), or 100% (complete with evidence) of weight. Teaching threshold 75/100, at least 8/10 in quiz, no unresolved critical blocker (duplicate effects, improper access, impossible reconciliation). Not certification.

## Glossary

API: programmable interface. Batch: periodic grouped processing. Event time: time of fact. Freshness: information currency relative to use. Idempotency: repetition does not multiply intended effect. Outbox: transactional register of events to forward. Retry: controlled further attempt. SLI: measured indicator. SLO: service objective. Trace: correlated path of operations. Replay: controlled event reprocessing. ADR: architecture decision record. RTO/RPO: recovery time and tolerated temporal data loss objectives.

## Sources and limitations

- [S1] [OpenAPI Specification](https://spec.openapis.org/oas/latest.html), primary specification, version changes: pin the version used in the contract.
- [S2] [OWASP API1:2023 Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), community guidance, not law.
- [S3] [RFC 9110, HTTP Semantics, §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), technical standard.
- [S4] [CloudEvents specification](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md), project source; main evolves, pin a stable release in production.
- [S5] [AWS Prescriptive Guidance, Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html), vendor technical guidance; does not prove universal financial benefit.
- [S6] [Google Cloud SLO API](https://developers.google.com/resources/api-libraries/documentation/monitoring/v3/python/latest/monitoring_v3.services.serviceLevelObjectives.html), technical documentation; targets and calculations are teaching assumptions.
- [S7] [OpenTelemetry — observability primer](https://opentelemetry.io/docs/concepts/observability-primer/), project documentation.

References identified by web research on 9 December 2026. Full source-by-source review, accessibility and final source version checks remain in a subsequent specialist review. No measured real-company data in this laboratory. Instructors may use the NASA case from Unit 1 to discuss semantic compatibility without treating it as causal evidence for a specific software pattern.
