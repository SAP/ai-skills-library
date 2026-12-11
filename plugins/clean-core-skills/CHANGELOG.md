# Changelog

All notable changes to the Clean Core Assistant plugin are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).  
Version numbers follow [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

- **MAJOR** — breaking changes to skill interfaces or fundamental restructuring
- **MINOR** — new knowledge content, new features, new skills
- **PATCH** — corrections, clarifications, small updates to existing knowledge

---

## [2.4.5] — 2026-12-11

- Remove personal and internal-only contact details from public metadata and integration knowledge files.
- Keep every skill aligned at the shared suite version; no functional skill changes.

## [2.4.4] — 2026-12-05

- Restore external README screenshots using reviewed, sanitized images while keeping internal originals excluded.
- Add general Agent Skills import guidance to the external README's Other AI tools section.
- Keep every skill aligned at the shared suite version; no functional skill changes.

## [2.4.3] — 2026-12-05

- Refresh the ATC assessment skill's bundled Cloudification Repository data directly from
  [SAP/abap-atc-cr-cv-s4hc](https://github.com/SAP/abap-atc-cr-cv-s4hc):
  released/deprecated objects increase from 44,541 to 45,148 (2025 FPS02, September 28),
  and classified objects increase from 8,588 to 8,978 (November 12). Source commit metadata
  is updated; dashboard scoring logic is unchanged.
- Align the plugin and every single-skill package at 2.4.3; no functional changes to other skills.


## [2.4.2] — 2026-12-04

- Add a portal-facing README.md to each skill, covering purpose, installation, usage,
  requirements, optional companions and limitations.
- Include the READMEs in single-skill and full-plugin packages, and enforce their presence
  during validation. Keep all skill and plugin versions synchronized at 2.4.2.

## [2.4.1] — 2026-12-04

### Changed

- Synchronized single-skill releases at 2.4.1: spec-compatible `metadata.version`, suite
  membership, optional companions, standalone routing fallback and per-skill changelogs.
- String-form `allowed-tools` and explicit runtime compatibility for the ATC tool.
- Individual ZIP downloads and marketplace upload/versioning guidance.
- Stable ZIP metadata and repository validation enforcing one plugin/skill release version.


## [2.4.0] — 2026-12-01

### Added

- **`clean-core-extensibility-atc-assessment`** — merged the ATC dashboard features from the
  ATCCheck fork (2.6.1) onto the RISE-aligned generator. Default scores, object/package
  counts and levels retain the upstream calculations and SAP Note 3761018 object-type set;
  regression tests compare these against `main`:
  - **Filter by Package** — a client-side bar on the Dashboard with wildcard terms (`Z*S4*`,
    comma-separated), an **Exact match** checkbox and an **Exclude packages** dropdown. It recomputes
    KPIs, levels, usage, upgrade summaries and Level D counts for the matched subset, re-sums and
    re-ranks referenced-SAP-object impact, and filters row tables and package-upgrade panels.
    Supports substring and `?` matching, searchable exclusions, post-filter Show-N and chart limits;
    **Clear** restores the full view.
  - **Fix-Once Leverage** — a KPI card plus an **Include Cross-Reference** table in All Data showing
    ABAP includes reported under multiple parent objects and the debt removable by fixing each include
    once, with clickable parent details and Excel export. Additive/derived — the headline score
    and levels are unaffected. Filtered savings retain the documented cross-package approximation.
  - **Production Usage (`--usage`)** — optional AGSCCL_OBJECT enrichment (XLSX / ZIP / CSV): a usage
    KPI card, usage dots on object names, a Sort-by-Usage dropdown and Usage / Last-Used columns in
    All Data, a usage legend and last-used sorting. Enrichment only; never changes scores or levels.
  - **`--object-set {rise,broad}`** — new toggle, default `rise` (the RISE with SAP Methodology
    Dashboard set per SAP Note 3761018). `broad` is an opt-in exploratory alternative (adds TABL, DTEL,
    ENHS, ENHX; drops BDEF, SXCI) that is **not RISE-aligned** and renders a warning + red banner.

### Changed

- **`clean-core-assistant`** (plugin 2.4.0) — version bump for the ATC feature merge above.
- **`clean-core-extensibility-atc-assessment`** — SKILL.md documents the six tabs (incl. the Level D
  investigation tab), the Filter-by-Package controls, Fix-Once Leverage, `--usage` and `--object-set`.

### Fixed

- Filtered Potential Score uses headline-basis successor reductions, including packages with only
  `DPRCTD_SUC` findings. The default headline calculation is unchanged.
- Unreadable/malformed ATC exports exit cleanly; invalid optional usage exports warn and fall back
  to debt-only output. Usage extraction/conversion files are removed after processing.
- Restored the complete Level D navigation and filter integration from 2.6.1; parent-detail and
  Excel-export visibility now respects the package filter and Show-N controls.


---

## [2.3.0] — 2026-10-12

### Added

- **`clean-core-extensibility` → `knowledge/11-sap-note-3758771-changelog-api-usage.md`** — SAP Note 3758771 (v8, released 08.10.2026): changelog support in the "Usage of APIs" ATC check. Deletions of classes, interfaces, function modules and CDS views (and their sub-artifacts) in released, classic and internal APIs are reported as warnings (Level C in the dashboard mapping) for S/4HANA 2023 → 2025 upgrades; includes prerequisites, activation via `SYCM_API_CLASSIFICATION_MANAGR`, and the prerequisite note list.

### Changed

- **`clean-core-extensibility`** (skill 1.3.0) — knowledge table, core topics and description cover the changelog; guideline 4 notes that the whitepaper, L300 deck and FAQ still describe the changelog as planned. `07-topic-atc-setup.md` lists Note 3758771 and the changelog warning in the check-behavior table.

---

## [2.2.1] — 2026-10-12

### Fixed

- **`clean-core-extensibility-atc-assessment`** — corrected the skill directory name in the run instructions; removed a reference to a non-existent `references/DASHBOARD-ENHANCEMENTS.md` and the no-op `--top` note; `generate_dashboard.py` now exits with a clear error instead of producing an empty dashboard when the ZIP contains no `atc_findings_*.xml`; description narrowed so knowledge questions about the score formula route to `clean-core-extensibility`.
- **`clean-core-extensibility`** — replaced outdated "RISE dashboard (future)" and Q4 2025 – Q2 2026 roadmap lines with the current state (dashboard live; SAP Note 3761018 for current scope); removed pointers to unbundled `sources/` files; read only the relevant knowledge files instead of all of them.
- **All knowledge skills** — Knowledge Gap Handling now has public wording, so the external build no longer contains an empty section or an instruction to log issues it cannot log.


---


---


---

## [2.0.0] — 2026-09-14

Initial deep-skill release covering all five Clean Core principles.

### Skills

- **`clean-core-general`** — cross-principle entry point; RISE Dashboard full reference; L1/L2 decks; Governance & Maturity framework; KPI framework
- **`clean-core-extensibility`** — whitepaper, FAQ, SAP Note 3578329, L300 deck, G&M (EXT-GOV-01–EXT-SYS-05), KPIs, ATC setup, Project Kernseife, SAP API Policy, SAP Note 3761018 (Object Type Harmonization, August 2026)
- **`clean-core-integration`** — whitepaper, L3 deck, SAP Note 3690029, KPIs, G&M (INT-01–INT-06)
- **`clean-core-data`** — whitepaper, L3 deck, KPIs + RISE Dashboard data KPIs, G&M (DAT-01–DAT-05)
- **`clean-core-operations`** — whitepaper, L300 deck, KPIs + RISE Dashboard Operations View, G&M (OPS-01–OPS-08)
- **`clean-core-processes`** — whitepaper (SAP1178764), KPIs (4 KPIs, SAP1240359), G&M (PRO-01–PRO-05)
- **`clean-core-extensibility-atc-assessment`** — Python tool generating HTML dashboard from SAP ATC findings ZIP (Technical Debt Score, Level distribution, top objects/packages, upgrade recommendations)

### Infrastructure
- Knowledge gap issue flow — skills offer to log `knowledge-gap` GitHub issues when questions exceed the knowledge base
