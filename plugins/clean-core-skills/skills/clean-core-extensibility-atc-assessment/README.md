# Clean Core ATC Assessment

Generate an HTML dashboard from an SAP ABAP Test Cockpit (ATC) findings ZIP export.

**Skill ID:** `clean-core-extensibility-atc-assessment`

**Release:** `metadata.version` in [SKILL.md](SKILL.md), synchronized with the plugin and all skills.

## What it produces

- Technical Debt Score, successor-aware Potential Score and Clean Core level distribution.
- Object/package rankings, upgrade candidates and Level D investigation views.
- Package filtering and Fix-Once Leverage estimates for shared includes.
- Optional production-usage enrichment, without changing headline debt calculations.

## Installation

Upload `clean-core-extensibility-atc-assessment.zip` as one skill to your marketplace or AI tool.
For a directory-based installation, unpack it into `clean-core-extensibility-atc-assessment/`,
with `SKILL.md` directly inside. Use the skill ID as the marketplace identity and
`metadata.version` as the upload version. Scripts and reference data are bundled.


## Usage

Attach or provide a path to an ATC findings ZIP, then ask:

- "Generate a Clean Core HTML dashboard from this ATC export."
- "Show our technical debt, upgrade candidates and Level D findings."

For direct execution, run from this skill's directory:

```bash
python3 scripts/generate_dashboard.py <atc-findings.zip> --out <report.html>
```

## Requirements and related skills

Requires Python 3.10+ and a host that permits shell execution. CSV usage enrichment needs no
additional package; XLSX enrichment needs `xlsx2csv` or `openpyxl`. Generation uses bundled
reference data without network access. Report charts and Excel export load CDN libraries
unless you supply local copies; a browser is needed to view the report.

No other skill is required. `clean-core-extensibility` is an optional companion for remediation
guidance; `clean-core-general` provides optional cross-principle context. Handoffs depend on
host support and companion availability.

## Limitations and further details

The export covers objects with findings, not the full landscape; objects absent from it are
not confirmed as Level A. The default `rise` object set is RISE-aligned; `broad` is exploratory
and not RISE-aligned. This tool produces HTML, not a PowerPoint.
See [SKILL.md](SKILL.md) for calculation rules, options and caveats, and
[CHANGELOG.md](CHANGELOG.md) for release history.
