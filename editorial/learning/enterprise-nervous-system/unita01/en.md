# From silos to the central brain

**The enterprise nervous system · Unit 1/4 · Advanced Professional · MANZO AI Knowledge & Prompt Lab**

Educational edition 1.0 — 10 December 2026. Planned duration: 300 minutes (120 for readings, 140 for the laboratory, 40 for assessment). Prerequisite: familiarity with at least one business process. Programming is not required.

## The professional mandate

This is not about choosing business management software. It is about determining which facts an enterprise can know, from which evidence, how promptly, and under whose responsibility. By the end you will be able to model an AS-IS process, choose authoritative sources for each domain, define semantic and reconciliation controls, design a TO-BE architecture, evaluate an AI use case and justify a go/no-go decision. The final dossier is a preliminary design, not a certificate of compliance.

The recurring case is a simulation: a food-service distributor with 25 employees, four departments and unsynchronised tools. A restaurant orders 40 cases, receives 36, and is invoiced for 40 at list price rather than the agreed price. Monetary values introduced in the activities are invented for the exercise. The historical cases have separate sources.

## Reading 1 · When an enterprise does not know itself

*20 minutes · Diagnosing fragmentation*

On Monday morning, Sales reports forty cases sold. Logistics reports thirty-six delivered. Finance reports forty invoiced. All three screens may be formally correct: they represent different events. The mistake arises when the enterprise confuses these events and treats them as equivalent. If a manager demands one number without clarifying the question, even the most sophisticated system will yield an ambiguous answer.

An information silo is a set of information that is difficult to access or reuse outside its organisational boundary. Separation may be technological, semantic, procedural or intentional for legitimate security reasons. Not all separation is a defect. Isolation becomes dysfunctional when it prevents an authorised process or causes uncontrolled reconciliation work. Fragmentation is not measured by counting applications but by examining dependencies, duplicated work and the consequences of errors.

**From everyday language to technical language.** A field called “quantity” could mean quantity ordered, allocated, dispatched, invoiced or returned. Syntactic interoperability allows the field to be transmitted; semantic interoperability allows recipients to interpret it in the same way. Information debt is used here as a management metaphor: the future cost of unmanaged compromises, not a standard accounting item. A data contract makes schema, units, meaning, constraints and responsibility for changes explicit. A file can satisfy a format while violating its intended meaning.

**Documented case — NASA, 1999.** In the Mars Climate Orbiter mission, impulse values exchanged between operations and navigation used pound-force seconds instead of newton-seconds (force multiplied by time, not force divided by time). The case illustrates the need to validate interface semantics as well as process controls. It does not establish that one particular check would have prevented the failure. [S1]

**Documented case — Public Health England, 2020.** The 4 October statement acknowledged a problem loading laboratory results, with 15,841 cases not included in time. Newspaper accounts of file limits should not be confused with the official statement; we do not attribute an exact mechanism without primary evidence. [S2]

**Documented case — JPMorgan, 2012.** The SEC describes weaknesses in controls, including spreadsheet processing errors. We do not reduce the losses to Excel or a single mathematical mistake. [S3] The professional should ask which independent control was missing, rather than merely which tool was used.

**Back to the enterprise.** Measure manual transcriptions per order, corrections per 100 invoices and monthly reconciliation hours. A hypothetical baseline of 120 orders per month, two three-minute transcriptions per order and eight fifteen-minute corrections produces 12 hours of transcription and two hours of correction: 14 hours monthly, assuming the activities do not overlap. This estimates labour, not total cost. Observe actual volumes and times, add the cost of controls and distinguish eliminable activities from essential ones.

**Reasoned check.** Two files show 40 and 36. Before correcting them, identify the event, unit, period and source. If they represent an order and a shipment, keeping the values distinct is correct.

## Reading 2 · Data truth is not a database

*20 minutes · Single Source of Truth and Master Data Management*

When Sales changes a price, Finance should not discover the change through a complaint. Nor should Finance modify invoices already issued merely because the current price changed. This apparent contradiction explains why a single source of truth is more sophisticated than a shared spreadsheet.

Single Source of Truth (SSOT) is a principle of information authority, contextual to the data and its use. A System of Record (SoR) is the authoritative system recording a particular domain or event. An organisation may have several coordinated SoRs. Master data describes relatively stable entities such as products or customers; transactional data records an event such as order confirmation or shipment; reference data defines categories or codes. Master Data Management (MDM) governs identification, deduplication, quality rules, sharing and conflict resolution for master data. A golden record is a consolidated representation produced under explicit rules; it is not an automatic guarantee of accuracy. DAMA is a methodological reference [S4].

**From technical language to everyday language.** Two customer records with identical names may refer to different people or entities. Merging automatically by name can compromise invoicing and privacy. Check authorised identifiers, handle ambiguous cases and preserve the provenance of mergers. A record with incomplete data does not become trustworthy because it is central.

The agreed price belongs to an agreement with a validity period. If the price changes from EUR 18 to EUR 20, an order confirmed at EUR 18 may have to retain that value under the contract. A versioned derived copy may be necessary to preserve history; it is not a second independent authoritative source. Data validity (when a fact applies in the real world) differs from when a system records it. If a correction arrives later, it must be possible to reconstruct which version was known at the time.

| Entity or event | Proposed authoritative source | Responsible function | Rule |
|---|---|---|---|
| Customer | CRM or governed master records | Sales | Unique identifier; approved deduplication |
| Price agreement | Terms register | Sales | Validity, approval and version |
| Confirmed order | ERP/order management | Sales | Agreed price frozen with reference to the agreement |
| Shipment | WMS/shipment register | Logistics | Actual quantity and order identifier |
| Issued invoice | Accounting system | Finance | Correction through an authorised process; no arbitrary overwriting |

**Responsibility.** The Data Owner is accountable for decisions on the domain; the Data Steward looks after data quality and metadata operationally; the Data Custodian oversees technical storage and security. These are organisational roles adopted here as a model, not legally mandated job titles. One person may perform several roles in a small enterprise, but permissions and responsibilities must remain understandable. The owner is not necessarily the person who enters the data.

**Reasoned check.** Should an order approved yesterday use a price list changed today? This cannot be decided without knowing the agreement, validity period and process rules. Design a source that enables both versions to be reconstructed.

## Reading 3 · Anatomy of an ERP

*20 minutes · Business systems architecture*

In a small enterprise, one management system may cover sales, purchasing and accounting. In a larger one, specialist applications coexist. The choice depends not on the product's appeal but on how the architecture supports operations. SAP's corporate history records its pursuit of integration and timely data in the early 1970s; RF is its original accounting system associated with real-time processing [S5]. This source documents the company's history, not market-wide effectiveness.

ERP (Enterprise Resource Planning): coordination of resources and processes; CRM (Customer Relationship Management): customer relationships and commercial activities; WMS (Warehouse Management System): warehouse operations; POS (Point of Sale): transactions at the checkout; BI (Business Intelligence): analysis and indicators. Boundaries may overlap. An ERP can be modular and distributed; a single physical database is not a universal requirement. OLTP means transactional processing, OLAP multidimensional analytical processing. A report can read a replica without permission to change the original fact.

**From everyday language to technical language.** Sales confirms 40 cases; the system reserves availability under company rules; the warehouse records a pick; the carrier delivers 36; Finance determines billable lines according to the contract and applicable rules. These events are not all simultaneous. The order passes through states: received, confirmed, partially fulfilled, closed. Do not confuse physical stock with available-to-promise quantity, which may depend on reservations, commitments and incoming supplies.

An integrated suite reduces certain interfaces but may increase vendor dependency and organisational rigidity. A best-of-breed approach selects specialised tools and requires more integration work. Davenport identifies trade-offs between standardisation and an enterprise's distinctive needs [S6]. Justify the choice through TCO (total cost of ownership: licences, migration, integration, training, operation, exit), process criticality and internal capabilities. Do not promise savings without a baseline.

**Documented case — Hershey, 1999.** The corporate report filed with the SEC describes difficulties after introducing the final phase of the integrated system, plus a separate loading-space constraint during peak periods [S7]. Migration is not merely technical: it requires verified starting data, end-to-end testing with representative volumes, exception handling, a transition plan and recovery. The case does not prove that ERP systems are universally unsuitable. We avoid unvalidated loss figures.

**Professional decision.** If the priority is preventing incorrect invoices, controlled integration between orders, shipments and accounting may suffice. A full ERP project is an option to compare, not a mandatory conclusion. Define success criteria and rollback before going live.

## Reading 4 · Following the data through a process

*20 minutes · AS-IS, TO-BE, Data Lineage and controls*

The warehouse manager says the shipment has left; the customer says four cases are missing. The useful question is not who is right in the abstract, but what evidence exists for each transition. An AS-IS process map describes what actually happens; a TO-BE map describes what should happen after the change. The former must be validated with those performing the work, otherwise an imaginary process is drawn.

Data Lineage describes data provenance and transformations from origin to subsequent uses. Process mapping instead describes activities, actors and decisions. A swimlane separates responsibilities by function graphically. A correlation identifier connects events belonging to the same order across applications. An audit trail preserves evidence of events or changes under applicable retention and protection rules.

**An error in transit.** A shipment request is retransmitted after a timeout. If the receiving system interprets the second request as a new order, it risks dispatching twice. Idempotency means repeating a particular operation with the same key does not produce further undesired effects. It does not mean every API is automatically idempotent. The contract must define the key, scope, duration and conflict handling; reconciliation remains necessary. Unit 2 explores queues, retries, events and latency in depth.

**Controls to design.** Preventive: validate identifier, unit, quantity and authorisation. Detective: reconcile orders, deliveries and invoices; flag discrepancies. Corrective: manage exceptions, approved corrections and controlled reprocessing. An effective control has a threshold, owner, evidence and action when it fails.

Teaching example: 40 cases ordered, 36 delivered, EUR 18 agreed per case, EUR 20 list price. Assume only delivered quantities are billed, without taxes, discounts or charges. Incorrect invoice: 40 × 20 = EUR 800; expected amount: 36 × 18 = EUR 648; difference: EUR 152. The quantity discrepancy equals 4 × 20 = EUR 80 at invoiced price; the price discrepancy equals 36 × 2 = EUR 72 on delivered quantity. Total EUR 152. The decomposition depends on calculation order, but the total must reconcile. No correction is issued automatically based on this simulation.

**Reasoned check.** Design the reconciliation rule, identify source and owner, and describe what happens if delivery is partial or price is missing. The system must distinguish an authorised exception from an error.

## Reading 5 · When data becomes usable by AI

*20 minutes · AI readiness, retrieval and reliability*

A manager asks a copilot which orders risk being late. The system finds a spreadsheet of planned shipments, an email with a change and a procedure document. Its answer may sound convincing, but which facts were valid when the question was asked? A generative model cannot independently settle a dispute between sources without criteria for doing so.

Retrieval-Augmented Generation (RAG) retrieves contextual information from a source and supplies it to the model to generate an answer. It does not guarantee truth, freshness or authorisation: retrieval may omit the right document, return an obsolete version or include hostile content. For accounting amounts and quantities, an authorised structured query and deterministic calculation are often preferable to freely generated numbers. The model can explain the result while citing the source and extraction date.

Data quality dimensions include accuracy, completeness, consistency, timeliness, validity and uniqueness. Measure them against the use: a delivery date can be complete but obsolete. No threshold fits every enterprise. For example, define order completeness as orders containing all mandatory fields divided by orders examined; if the denominator is zero, the measure is unavailable. Freshness measures age or delay against an explicit threshold. A timestamp alone does not establish accuracy.

In February 2025, Gartner forecast that 60% of AI projects unsupported by appropriately prepared data would be abandoned through 2026 [S8]. This is a conditional forecast, not an observed percentage of all failed projects. We lack independent verification of the outcome. Measuring the specific use case is more useful than generalising a statistic.

**MANZO AI protocol, teaching proposal.** Define the question, user, authoritative source, reference date, calculation, expected outcome and abstention behaviour. Prepare tests with known answers and negative cases: missing source, duplicates, expired price, unauthorised request. Assess correctness, citation, permission compliance and appropriate abstention separately. A correct answer obtained by violating permissions is a failure, not a success. Do not submit confidential real data to public services.

**Documented case — Moffatt v. Air Canada, 2024.** The British Columbia Civil Resolution Tribunal decision concerns incorrect fare information supplied by a chatbot. The total ordered was CAD 812.02, including CAD 650.88 in damages plus other amounts [S9]. The context is Canadian; do not directly infer an Italian legal rule. The lesson for this course is to maintain authorised sources and verify what is communicated to customers.

**Reasoned check.** The copilot cannot find the promised delivery date. The appropriate response is to identify the missing data and verification procedure, not estimate it without notice.

## Reading 6 · Governing information and autonomy

*20 minutes · Authorisation, traceability and go/no-go decisions*

The director wants to know whether orders are profitable; an employee wants to know which cases to prepare. Both may access the assistant, but this does not mean both should see the same information. The convenience of one interface does not authorise indiscriminate access.

Role-Based Access Control (RBAC) assigns permissions to roles; Attribute-Based Access Control (ABAC) considers attributes such as context, department and data classification. Least privilege requires access to be limited to what is necessary for the function [S10]. An assistant with technical credentials must not bypass the individual user's permissions. Enforce authorisation in the service accessing data and at the action layer; do not delegate it solely to a prompt. Separate reading, proposing and writing. A log must document the action and necessary evidence without needlessly storing personal information.

OWASP treats excessive agency as a risk arising from tools, permissions and autonomy beyond what is necessary [S11]. An assistant drafting a credit note should not be able to issue it without appropriate control. Human oversight must be meaningful: sufficient information, time, competence and authority to stop. A blind confirmation button is not an effective control.

GDPR Article 5(1)(c)–(d) establishes minimisation and accuracy of personal data [S12]. An authoritative-source architecture may help corrections and limit copies, but does not guarantee compliance. Purpose, legal basis, retention, security and rights require specific assessment. AI Act Article 10 governs data and data governance for high-risk systems to which the provision applies; it does not impose the same duty indiscriminately on every copilot. Classification requires examining intended purpose, Article 6 criteria and the annexes. Regulation (EU) 2026/1744 modifies the timetable: for Sections 1–3 of Chapter III, 2 December 2027 for high-risk systems under Article 6(2) and Annex III, and 2 August 2028 for systems under Article 6(1) and Annex I. Other obligations have other dates [S13]. Consult the applicable text and a qualified professional for the specific case.

**Decision.** A process achieving a high maturity score may still be ineligible for authorisation. Unverified sources, unauthorised access, lack of control over critical writes and inability to reconstruct results are blocking conditions in our laboratory. The score is indicative; it does not certify safety. A limited read-only pilot with synthetic or appropriately authorised data may be more suitable than operational release.

**Reasoned check.** An employee asks the copilot for customer margins without authorisation to view them. The system must deny access without disclosing values, log the event according to policy and identify an authorised channel. Technical ability to answer does not constitute permission.

## Laboratory · Enterprise Control Room

140 minutes. Individual work or groups of 3–4. Use only the synthetic case or appropriately authorised and minimised data. The interactive laboratory uses the synthetic case; optionally save your contribution in the browser to revisit in the final project.

| Phase | Minutes | Deliverable |
|---|---:|---|
| 0. NASA, PHE and JPMorgan analysis | 15 | Data, interface, evidence limitations, proposed control |
| 1. AS-IS map | 25 | Activity, department, input/output, tools, times |
| 2. Diagnosis and quantification | 20 | R/V/L/M/P/D/S risk register, estimates and three priorities |
| 3. TO-BE design | 30 | Data owner, SoR, identifiers, rules and controls |
| 4. Readiness and permission tests | 30 | Five tests, including at least one denial and one missing datum |
| 5. Decision and roadmap | 20 | Justified go/no-go, 30/60/90-day actions, dossier |

Original codes retained across languages: R manual re-entry; V version; L latency; M missing data; P person dependency; D definition; S tool capacity limit. Teaching addition: A authorisation. A datum can have an owner while its provenance remains unproven: record both separately.

### Dossier and assessment

Produce a map, three priority risks with evidence, authoritative-source register, five tests, role/permission matrix, reconciled economic calculation, decision and roadmap. Proposed rubric (0–4 per criterion; score = level/4 × weight): diagnosis and map 20; quantification 15; architecture and responsibility 25; test quality 15; governance 15; roadmap and justification 10. Total 100. Teaching pass: ≥75/100, at least level 2 for every criterion and no ignored blocking condition. Level 0 is absent, 1 generic, 2 applied but incomplete, 3 coherent and evidenced, 4 complete with limitations, exceptions and verification. Final assessment comprises ten explained scenarios, crossword and reasoned feedback (40 minutes). The quiz does not replace dossier assessment.

## Professional glossary

| Term | Operational definition |
|---|---|
| Silo | Information boundary obstructing legitimate reuse |
| SSOT | Contextual authority of the valid version |
| SoR | Authoritative recording system for a domain |
| MDM | Governance of master data and identities |
| ERP / CRM / WMS / POS | Resource planning / customer relationships / warehouse / point of sale |
| OLTP / OLAP | Transactional / analytical processing |
| Lineage | Data provenance and transformations |
| Data contract | Agreement on schema, semantics, constraints and changes |
| Data Owner / Steward / Custodian | Domain accountability / operational care / technical custody |
| AS-IS / TO-BE | Current process / target process |
| Idempotency | Repetition without additional unwanted effects |
| RAG | Retrieval-augmented generation |
| RBAC / ABAC | Role-based / attribute-based access control |
| Audit trail | Record of events and changes |
| Readiness | Suitability for a use case, not certification |

## Sources and limitations

These sources support the specific attributed facts. Architectures, thresholds, calculations, exercises and rubrics are MANZO AI proposals, not study results. Web verification was conducted on 9 December 2026; not every source was examined in full.

- **S1** NASA, Software Engineering Handbook, SWE-002: [impulse units and information exchange](https://swehb.nasa.gov/spaces/7150/pages/16449822/SWE-002%2B-%2BSoftware%2BEngineering%2BInitiative). Institutional source.
- **S2** Public Health England, [statement on delayed reporting, 4 October 2020](https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases). Primary source; does not establish the Excel mechanism.
- **S3** SEC, [News Digest, 19 September 2013](https://www.sec.gov/news/digest/2013/dig091913.htm). Institutional source; does not attribute all losses to spreadsheets. Original task force report identified but not examined in full.
- **S4** DAMA International, [DMBOK](https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/). Professional framework; full volume not consulted.
- **S5** SAP, [history 1972–1980](https://www.sap.com/about/company/history/1972-1980.html). Corporate source on its own history.
- **S6** T. H. Davenport, [Putting the Enterprise into the Enterprise System](https://hbr.org/1998/07/putting-the-enterprise-into-the-enterprise-system), HBR 1998. Professional article; full reading remains pending.
- **S7** Hershey Foods, [Annual Report 2000, SEC](https://www.sec.gov/Archives/edgar/data/47111/000105394901500005/d70393.htm). Primary corporate source.
- **S8** Gartner, [Lack of AI-Ready Data Puts AI Projects at Risk](https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk), 26 February 2025. Commercial forecast, not measured outcome.
- **S9** Moffatt v. Air Canada, 2024 BCCRT 149; [CanLII Blog, November 2026](https://blog.canlii.org/2026/11/) for amounts; [decision identified in original material](https://www.thesedonaconference.org/sites/default/files/meeting_paper/Moffet%20v%20AirCanada.pdf), pending full review. Indirect verification of amounts.
- **S10** NIST, [least privilege](https://csrc.nist.gov/glossary/term/least_privilege); [SP 800-53 Rev. 5](https://doi.org/10.6028/NIST.SP.800-53r5). Technical reference, not a general EU obligation.
- **S11** OWASP, [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/). Community technical guidance.
- **S12** [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679), Article 5. Legislation.
- **S13** [AI Act, Regulation (EU) 2024/1689 consolidated](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng) and [Regulation (EU) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj). Legislation; applicability requires case-specific assessment.

### Editorial decisions register

The two original attachments remain unchanged. The distributor case and restaurant variant (order ticket → kitchen/bar → stockroom → checkout) are retained as transfer paths. Gartner figures about data quality, Panko spreadsheet figures and SAP market figures are excluded from the main text because samples, methodologies or wording are insufficiently examined for this level. The original Hershey and JPMorgan secondary sources are replaced for the claims used by institutional or corporate sources. Localisation and native integration have undergone automated testing; full legal review, independent language review, manual accessibility and user testing remain outstanding.
