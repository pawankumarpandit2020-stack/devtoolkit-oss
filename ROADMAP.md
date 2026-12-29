# Roadmap

This roadmap is directional, not a promise. Work will follow real user feedback and maintainer capacity.

## First 90 days

**Days 1–30 — establish trust:** publish the initial CLI, keep CI green, document supported checks and limitations, invite feedback from maintainers, and triage usability reports. Track issues and contributor response time; do not optimize for vanity metrics.

**Days 31–60 — improve practical coverage:** use community examples to prioritize manifest formats and report clarity, add focused fixtures and edge-case tests, and gather opt-in feedback about false positives. Publish a first version only after installation and upgrade paths are exercised.

**Days 61–90 — sustain contribution:** refine onboarding from contributor experience, review dependency-format requests, and decide whether registry-backed freshness checks merit an opt-in design. Publish transparent usage and release notes if actual package downloads or GitHub activity become measurable.

## Candidate areas

- More dependency manifest formats and reliable lockfile-to-manifest comparisons.
- Optional registry lookups with explicit network, privacy, and rate-limit controls.
- GitHub Actions output annotations and SARIF only if users need them.
- Configuration for organization-specific health policies.
- Localization and accessibility improvements to generated output.

No adoption or growth targets are asserted before baseline data exists.
