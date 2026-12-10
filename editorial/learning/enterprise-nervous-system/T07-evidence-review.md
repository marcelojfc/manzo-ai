# T07 — Editorial evidence review (10 December 2026)

Scope: targeted external verification of selected claims, not full legal review or independent bilingual review. The Italian source is the baseline; no release manifest gate is changed.

| Claim | Evidence inspected | Result |
|---|---|---|
| PHE delayed reporting October 2020 | https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases and https://www.gov.uk/government/speeches/coronavirus-update-on-testing-and-treatments | Official statement confirms reporting delay and failed automated file transfer; does not establish Excel mechanism alone. |
| JPMorgan CIO controls | https://www.sec.gov/news/digest/2013/dig091913.htm | SEC explicitly describes spreadsheet miscalculations and deficient controls; no causal claim about entire loss. |
| Gartner February 2025 | https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk | Search-indexed publisher excerpt confirms 60% prediction through 2026, conditional on lack of AI-ready data. Direct access blocked; not observed outcomes. |
| Moffatt v Air Canada | https://blog.canlii.org/tag/hotoncanlii/ | CanLII blog excerpt confirms CAD 650.88 damages, CAD 812.02 total. Secondary confirmation, judgment not fully reviewed. |
| AI Act Art. 14 | https://eur-lex.europa.eu/eli/reg/2024/1689 (consolidated 27 July 2026); https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32026R1744 | Human oversight applies to high-risk systems subject to applicability. 2026/1744 exists and amends AI Act; no blanket application date or legal classification inferred. |
| OWASP Excessive Agency | https://genai.owasp.org/llm2026/llm032026-excessive-agency/ | 2026 guidance exists, not binding law. |

Remaining: primary NASA/Hershey/Moffatt full source passages, remaining technical/sector references and claim-by-claim bilingual fidelity. Do not mark source_and_legal or translation_fidelity PASS. Accessibility: targeted automated control labels, image labels, skip keyboard and non-color crossword feedback; no manual screen-reader test, no WCAG certification. Full-site regression: prior Chromatic run 48511625402 failed at Spanish 768px hero stacking. CSS patch explicitly assigns rows only below 1100px; retain original assertion and review new CI evidence before PASS.
