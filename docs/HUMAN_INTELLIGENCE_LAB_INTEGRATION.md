# Human Intelligence Lab — integration checkpoint

Status: DRAFT / NOT RELEASED. Editorial sources expanded beyond the proposed 19,000-byte benchmark in all three languages; substantive review remains mandatory. The native renderer reuses the established final-two course template, shared diagrams, crossword and quiz. The Academy inventory uses the common card component. The six curated Home cards stay unchanged by design. The experimental HAF research protocol and assessment keys are NOT published.

## Preview build
Run after the existing course publishers and before the unified Academy catalog publisher: `python3 theme/publish-human-intelligence-lab.py --site _site`. Then run `python3 theme/publish-academy-catalog.py --site _site` and the normal navigation/SEO checks. Production and QA workflow wiring is proposed on this feature branch only; do not merge until the build, browser QA and editorial review pass.

## Release gates
- Review the expanded native-language sources and scientific wording.
- Build the site; verify four diagrams, 8-word crossword, 10 explainable quiz items, four public lab stages, actual export and keyboard navigation per locale.
- Verify the new card against two native Academy cards at 390/768/1440 px; maintain the curated six on Home unless explicitly redesigned.
- Check no research keys, no sensitive data, no remote submissions; the delayed task is planned, not measured.
- Review translations and accessibility; no claim of validated HAF.

## Approved v1.0 release — 2026-12-07

The owner explicitly approved the public educational release, merge of legacy PR #83, GitHub Pages publication and public URL QA, retaining the declared limitations. Legacy merge: `a7ae7655534c9e67db8fa1a6cd31eb52a96a3d4c`. Automated QA on the approved source passed in IT/EN/ES. The legacy Pages deployment was blocked by the verified-address compatibility gate. This targeted port into the canonical `marcelojfc/manzo-ai` repository preserves the migrated site and requires its own CI and deployment checks. No independent pedagogical, linguistic or full WCAG review or human visual review has been performed. HAF is not scientifically validated; the public guide is predefined, not generative. No research keys are included.
