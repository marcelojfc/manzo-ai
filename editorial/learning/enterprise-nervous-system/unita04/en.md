# The enterprise as an intelligent ecosystem

**MANZO AI · Professional Series · Unit 4/4 · 5 hours · Educational edition 1.0**

This unit resumes the food-service distributor case. Order O-001 for 40 cases, shipment S-001 of 36 cases at the agreed price of €18 each, and the erroneous €800 invoice form the starting point. New lots, partners, times and financial values are simulated. Billing is assumed to reflect delivered quantities at the agreed price, excluding taxes. Shipment corrections tested in Unit 2 are alternative branches, not additional actual deliveries.

**Learning outcomes:** design an information contract with a partner, reconstruct a chain of custody, distinguish observations from scenarios, select resilience controls, evaluate an investment and defend a release decision. Prerequisites: Units 1–3 or equivalent skills. No programming required.

**Learning path:** six 20-minute readings (120 min), laboratory and capstone (150 min), assessment and discussion (30 min). The final dossier reuses evidence from previous units; if unavailable, use the reference case and declare the limitation. Thresholds are educational, not certifying.

## Reading 1 · The enterprise does not end at its boundaries

At nine, the restaurant opens its management application: delivery is marked complete. The distributor sees a closed order. The carrier has proof of delivery for 36 cases, but the restaurant requested 40. Each participant may be reporting a true fact, yet none has the whole story. Even an internally integrated organisation may produce an incomplete representation when it depends on other enterprises.

**Technical formalisation.** The supply chain is the network of participants and activities coordinating materials, information and economic flows to satisfy demand. The value chain examines how activities contribute to value creation: it is not simply physical transportation. These models overlap but answer different questions. A quantity discrepancy is a service problem; product unavailability may also compromise the value the restaurant offers its customers.

Order-to-cash follows ordering, fulfilment, billing and collection; procure-to-pay follows purchase requisition, supplier order, receipt, invoice and payment. They are complementary perspectives: a sale for the supplier is a purchase for the customer. Identifier O-001 may not exist in the carrier's system. Map customer order, shipment and proof of delivery without assuming that they share an identifier or lifecycle.

**Simulated case.** The distributor reserves 40 cases, loads 36 and delivers 36. The carrier uses “complete” to refer to the route, not to fulfilment of the order. If the ERP automatically translates this status into complete order fulfilment, it creates a semantic error. The logistics event must retain its original meaning, quantity and shipment reference. The commercial process must then reconcile the remaining four cases and decide whether to fulfil them later or cancel them with authorisation.

**Professional method.** Construct a swimlane map with four actors: supplier, distributor, carrier and restaurant. For each step specify who produces the data, who receives it, which status changes and who can correct it. Distinguish source ownership from access rights: being the authoritative source of its own scan does not give the carrier the right to change the commercial price. An event can be disputed; authoritative does not mean infallible.

The ASCM SCOR Digital Standard [F1] provides a reference for supply-chain processes and indicators. We use its focus on outcomes such as reliability and responsiveness to avoid assessing a department in isolation. A warehouse that reduces its processing times by sending incomplete orders can improve a local indicator while worsening a customer indicator. The framework is not a promise of performance, and our worksheet is not a certified SCOR benchmark.

**Return to practice.** Define “fulfilled order” through observable criteria: quantity, timing, authorised substitutions and documentation. Identify evidence distinguishing a partial delivery from a complete order. Without agreement on meaning, do not automate the transition to the final status.

## Reading 2 · Trust between organisations

A supplier proposes giving the distributor access to its entire database so that “phone calls will no longer be necessary”. This is a shortcut: full access may expose terms negotiated with other customers, personal data and irrelevant information. Useful integration is not about exposing the greatest quantity of data but about exposing necessary information under rules understood by both parties.

**Technical formalisation.** A data contract specifies schema, semantics, producer, consumer, identifiers, versions, quality expectations, error handling and responsibilities for changes. It is a technical and operational agreement; it does not necessarily replace a legal contract. Before imposing a schema, check whether a common vocabulary exists. GS1 EPCIS enables representation and exchange of visibility events across organisations: objects, time, location, context and conditions [F2]. It does not require the same ERP and does not by itself prove a scan corresponds to the physical world.

**Simulated case.** The 36 delivered cases are associated with lot L-104. Lot L-105 remains at the depot. The carrier communicates an event with timestamp, event identity, reference to S-001, lot, quantity and unit of measure. This representation is inspired by EPCIS dimensions but is not a conformant serialisation. The distributor checks the partner's authorisation, the reference and whether the quantity has already been processed. If the lot is missing, do not infer it from the catalogue: suspend the link and request a traceable correction.

For food operations, Article 18 of Regulation (EC) 178/2002 governs traceability throughout the chain; among other things, operators must be able to identify their suppliers and other businesses to which they have supplied products [F3]. Further obligations and sector-specific rules exist. We do not simulate the entire management of an actual recall. Information reconstruction assists the responsible professional in determining scope but does not automatically authorise withdrawal or public communication.

**Legal boundary.** The Data Act (Regulation (EU) 2023/2854) generally applies from 12 September 2025, subject to specific provisions and dates. It governs, among other matters, access to and use of data from connected products and related services, with safeguards and conditions [F4]. It is not an unrestricted right to query partners' ERPs. Assess purpose, legal basis where required, trade secrets, security, roles and contractual obligations for each exchange. The GDPR remains relevant for personal data. Do not infer legality merely from the existence of an API.

**Professional application.** Write a minimal delivery-event contract: event_id, shipment_id, lot_id, quantity, unit, event_time, schema_version, issuer. State the deduplication rule for producer and event, field semantics, correction procedure, minimum supported version and outcome for missing data. For quantities expressed in cases, identify the product and pack represented. If a partner changes the pack, explicitly manage the product code or conversion.

**Exercise.** Define two views of the same event: a customer view limited to its own order and a logistics view containing transport references. Identify a field that should not be transmitted and explain why. Apply authorisation before displaying or delivering data; do not delegate it to a generative model.

## Reading 3 · The digital twin of the enterprise

The manager wants to know what would happen if the main supplier were three days late. The dashboard shows today's inventory but cannot answer the question about the future. A spreadsheet can help build a scenario; a more advanced model can be fed with operational observations. Neither representation is automatically a reliable forecast.

**Technical formalisation.** A digital twin is a digital representation linked to a real entity or process, maintained in relation to its state and designed for a specified purpose. In manufacturing, NIST discusses the ISO 23247 framework and requirements for verification, validation and credibility [F5–F6]. A descriptive dashboard, static model and what-if simulation are not automatically synchronised digital twins. Frequency and direction of information exchange depend on purpose. This unit's laboratory deliberately uses a static what-if model, without real telemetry or an operational replica.

**Simulated case.** The distributor has 72 usable cases, expected demand of 24 per day and a supplier normally delivering in two days. Theoretical coverage is 72/24 = 3 days. If a delay increases the total lead time to five days, estimated demand before delivery is 120 cases and the shortage is 48. An alternative supplier can deliver 30 after two days. Under the same assumptions, the remaining shortage falls to 18. The calculation assumes uniform consumption, actual availability, no further receipts and an alternative delivery before stock is exhausted; it is not a probabilistic forecast.

These figures do not describe lot L-104 in the delivery case: this is a new procurement scenario using aggregated inventory. Mixing the scopes would generate false precision. Define horizon, unit, time granularity and relevant population. If actual demand doubles, cases are already reserved or a lot is unavailable, the result changes.

**Verification and validation.** Verification asks whether the model implements the specified rules correctly. Test zero demand, zero lead times, late alternative deliveries and negative values. Validation asks whether it is fit for purpose: compare results with observed orders and consumption, check errors and deviations and document when not to use it. A mathematically correct model may rely on inappropriate operational assumptions. Quantifying uncertainty requires distributions or intervals supported by data; three arbitrary scenarios are not confidence intervals.

**Return to practice.** Calculate the shortage with and without the alternative. Vary demand and delay separately. If the alternative arrives after the horizon, it cannot cover earlier demand. If it arrives after stocks are exhausted, it may reduce the final shortage but cannot undo the service disruption. The simulator preserves this distinction with an estimate of the deficit before arrival. Do not allow an agent to issue a real purchase order solely on the model's basis: availability, cost and purchasing authority must be checked.

## Reading 4 · When a link in the chain breaks

The cheapest supplier receives every order. The decision improves the unit price but eliminates an operational alternative. One morning its system does not respond. The distributor does not know whether the order was received, whether goods are on their way or whether another source is necessary. Blindly repeating the order might generate a second delivery.

**Technical formalisation.** Resilience is the ability to absorb, adapt to and recover from disruptions while maintaining or restoring essential functions. A continuity plan identifies critical processes, dependencies, responsibilities and degraded operating modes. Recovery Time Objective (RTO) specifies a target recovery time; Recovery Point Objective (RPO) specifies tolerable data loss expressed in time relative to recovery. They are targets to test, not guaranteed results. Risk depends on impact, exposure, controls and uncertainty. NIST SP 800-161 Rev. 1 Update 1 [F7] addresses ICT supply-chain cybersecurity risk; it is not a general standard for every logistics risk or Italian law.

**Simulated case.** The supplier's receiving API times out after a POST. Purchase order PA-001 might have been recorded. The responsible person suspends non-idempotent retries, checks the operation identity with the partner and records a decision. If the carrier's traceability system is unavailable, an authorised manual proof of delivery may be used, but an unreconciled delivery must not be automatically marked validated. When service resumes, compare manual and digital evidence and resolve discrepancies without duplicating effects.

Continuity must also consider dependency on the AI provider. If the model is unavailable, a deterministic rule must still calculate 36 × 18. If the document index is stale, the assistant abstains from recommending a procedure. If user identity cannot be verified, the service protects access. Functions differ in criticality: consultation of a manual may be suspended while logistics may require an approved alternative route.

**Professional decision.** Build a worksheet with dependency, risk, trigger, responsible person, immediate action, recovery and required evidence. For an alternative supplier, verify capacity, quality, contractual conditions, traceability and times; a second telephone number is not enough. For a backup, verify restoration rather than a “backup complete” message. For a technology partner, consider access management, incident notifications, credential revocation and exit arrangements.

**Exercise.** Three incidents: partial delivery without evidence, supplier unavailability, lot alert. For each indicate what to block, whom to notify and which evidence is required before resuming. For food traceability, distinguish identifying affected products and customers from the legal and operational withdrawal/recall procedure, which requires competent personnel and verification of applicable obligations [F3]. The laboratory sends no notices and determines no food-safety suitability.

## Reading 5 · What integration is really worth

A project promises to save ten hours a month. The manager multiplies the hours by staff cost and announces a saving. But if wages remain unchanged and nobody uses the freed time productively, money does not automatically enter the cash account. Professional analysis distinguishes theoretical capacity, realised benefit and financial flow.

**Technical formalisation.** Total Cost of Ownership (TCO) includes initial costs, licences, operation, maintenance, controls, training, migration and exit over a defined horizon. Simple ROI relates net benefit to total cost; define the indicator before comparison. Simple payback measures the time when cumulative flow recovers the initial investment. Net present value discounts future flows and requires a reasoned choice of rate and horizon. Our exercise uses undiscounted ROI and payback, excluding taxes, inflation and residual value. It is not an actual financial plan.

**Simulated case.** Initial investment €4,800; operating costs €200 per month; potential gross benefit €800 per month, of which 75% is assumed realisable. Estimated realised monthly benefit is €600, net operating benefit €400. After twelve months total cost is €7,200, realised gross benefit €7,200, net benefit zero, ROI 0% and payback 12 months. At 50% realisation, monthly net benefit falls to €200, payback becomes 24 months and twelve-month ROI is −33.3%. If monthly net benefit is zero or negative, there is no finite payback in this model. Do not confuse realised gross benefit with net profit.

To estimate freed capacity, observe volume, time before and after, and necessary checking time. Example: 120 operations × (5−2) minutes = 360 minutes, six hours monthly. This is estimated capacity, not a salary reduction. If those six hours prevent documented overtime, a measurable cash benefit may be attributed; do not add the value of the hours again as another benefit. Measure avoided costs, incremental margin and risk separately, avoiding double counting.

**Supply-chain indicators.** In a sample of 100 orders, 94 are on time, 96 in full and 91 meet both conditions. Educational OTIF is 91/100 = 91%, not the average of the two percentages and not their product without an unproven independence assumption. Define the on-time window, requested quantity, excluded orders and evidence source. SCOR [F1] distinguishes performance attributes; a single indicator does not capture overall reliability. No sector benchmark is claimed.

**Decision.** Compare low, central and high scenarios using consistent cost and benefit definitions. Positive ROI cannot override a safety or legal gate. Negative first-year ROI may be justified by obligations or later benefits if the reasoning is explicit. Ask which evidence would warrant reconsideration after 30 or 90 days.

## Reading 6 · From architecture to transformation

The digital project is ready on paper. Staff continue using the old spreadsheet because the new system does not handle a frequent case: seasonally negotiated prices. Forcing adoption without correcting the process creates a new silo. Transformation succeeds only when people can work under the new rules and systems produce verifiable results.

**Technical formalisation.** AS-IS architecture documents actual operation, not the ideal organisation chart. TO-BE describes a verifiable future state. An Architecture Decision Record retains the problem, alternatives, decision, consequences and reconsideration criterion. Change management covers training, responsibilities, adoption, exceptions and measurement; installing software is only one part. Cutover requires entry, exit and rollback criteria; temporary parallel operation must reconcile data, not perpetuate competing truths.

**Capstone — design an enterprise that knows when to stop.** Return to O-001: identify the authoritative price (commercial department), shipment (warehouse), delivery (carrier evidence) and amount to reconcile (administration). Introduce the delivery contract from Reading 2. Define a justified freshness threshold and operation identity; then connect a read-only AI function limited to role-authorised data, with abstention when sources are incomplete. Only after a documented pilot may draft preparation be considered. Critical writes remain outside the scope of this course. Approval must apply to the specific version and action, and expire when preconditions change.

**Proposed adoption sequence:** first 30 days, map and verify sources and responsibilities; by 60 days, test a partner flow in a test environment, with reconciliation and return to previous operation; by 90 days, assess a read-only AI pilot with positive and negative cases, without promising release. These are planning horizons, not guaranteed deadlines. Budget, capacity and dependencies may require a different sequence.

**Decision gates:** data authority and quality, transition integrity, permissions, abstention and stop tests, continuity and partner responsibilities. A critical violation cannot be offset by a high average score. Without evidence the gate remains unverified; self-declaration is not testing. The simulator records a reasoned decision but checks no real infrastructure. Even a favourable outcome permits only proposing the educational pilot, not authorising production.

**Final delivery.** Defend the dossier before a colleague acting as risk owner. The colleague chooses an unannounced incident, changes a financial assumption and asks for a data source. Assess whether you can reconstruct the method without relying on dashboard appearance. If the dossier cannot be reproduced, specify missing evidence. The final product is not a list of software but a justified, verifiable and, within process limits, reversible business decision.

## Laboratory and capstone · Ecosystem Control Room (150 minutes)

| Phase | Minutes | Deliverable |
|---|---:|---|
| AS-IS map and partner boundaries | 25 | Sources, actors, identifiers and risks |
| Contract and traceability | 25 | Data contract, reconciliation outcome |
| What-if and continuity | 25 | Scenarios, shortage, recovery plan |
| Business case | 25 | TCO, ROI, OTIF, sensitivity |
| TO-BE and gates | 35 | Architecture, controls, decision and roadmap |
| Peer review and synthesis | 15 | Dossier and reviewer observations |

The laboratory provides the simulated case and fields to record decisions and evidence. To transfer it to a real enterprise, use fictional identifiers or authorised data; do not upload secrets or personal data. The contribution can optionally be saved in the browser and reviewed in the final project; no file export is needed. No automatic saving.

## Final project rubric (100 points)

| Criterion | Weight | Required evidence |
|---|---:|---|
| AS-IS diagnosis and sources | 20 | Map, owners, versions, friction points (U1) |
| Integration and contracts | 20 | Event, partner permissions, deduplication, reconciliation (U2/U4) |
| Operational AI and control | 20 | Scope, authorisation, abstention, stop, negative tests (U3) |
| Resilience and traceability | 15 | Scenario, owners, recovery and evidence |
| Economic assessment | 15 | Assumptions, reproducible calculations and sensitivity |
| Roadmap and defence | 10 | Sequence, responsibilities, success criteria and peer review |

For each criterion the reviewer awards 0, 0.5, 0.75 or 1 of its weight: absent; partial; complete with declared limitations; complete, consistent and reproducible. Proposed educational threshold: 75/100, at least half the weight in each criterion and every critical gate documented and passed for the educational case. The quiz does not replace the rubric. No professional certification or real authorisation.

## Glossary

**EPCIS**: GS1 standard for exchanging visibility events. **Data contract**: agreement on data, semantics and responsibilities. **OTIF**: share of orders delivered on time and in full according to shared definitions. **RTO**: recovery time objective. **RPO**: tolerable temporal data-loss objective. **TCO**: total cost of ownership over the selected horizon. **ROI**: return relative to cost under a stated formula. **Digital twin**: digital representation maintained in relation to a real entity for a purpose. **Cutover**: operational transition to the new system. **Rollback**: controlled return procedure. **ADR**: reasoned record of an architectural decision.

## Sources and limitations

- **F1** ASCM, SCOR Digital Standard, Performance: https://scor.ascm.org/performance/introduction — sector framework, not the case benchmark.
- **F2** GS1, EPCIS/CBV Linked Data Model: https://ref.gs1.org/epcis/ — standard source; the course example is not certified conformant.
- **F3** Regulation (EC) 178/2002, Articles 18–19: https://eur-lex.europa.eu/eli/reg/2002/178/oj/eng — original text; check consolidated version and sector rules before release.
- **F4** Regulation (EU) 2023/2854: https://eur-lex.europa.eu/eli/reg/2023/2854/oj/eng ; European Commission: https://digital-strategy.ec.europa.eu/en/policies/data-act — general framework, not a specific contract applicability assessment.
- **F5** NIST, Manufacturing Digital Twin Standards: https://www.nist.gov/publications/manufacturing-digital-twin-standards — technical reference, not full ISO text.
- **F6** NIST, Credibility Consideration for Digital Twins in Manufacturing: https://www.nist.gov/publications/credibility-consideration-digital-twins-manufacturing — verification/validation; the lab's what-if model is not a real digital twin.
- **F7** NIST SP 800-161 Rev. 1 Update 1: https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final — ICT cybersecurity risk, not a general legal obligation.

Institutional references identified through web research on 9 December 2026; no complete examination of regulations or paid ISO standards was undertaken. Cases and figures are teaching assumptions with explicit formulas. Detailed bibliographic, editorial, legal and trilingual review is still required in a subsequent specialist review.
