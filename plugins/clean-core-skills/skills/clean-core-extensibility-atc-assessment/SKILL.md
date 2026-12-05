---
name: clean-core-extensibility-atc-assessment
description: >
  Generates a Clean Core ATC Assessment Dashboard from an SAP ATC findings ZIP export.
  Produces a self-contained HTML report in SAP Horizon look & feel covering:
  Technical Debt Score, successor-aware Potential Score, Clean Core Level Distribution,
  object/package debt rankings, Level D investigation, referenced SAP object impact,
  Fix-Once Leverage for shared includes, package filtering, and optional production usage.

  Use this skill whenever the user provides or mentions an ATC findings ZIP file,
  wants to analyse their clean core technical debt, asks for a clean core dashboard,
  wants to understand their Level D / Level C distribution, or wants their own technical
  debt score, potential score, or successor-available findings calculated. Produces HTML only —
  not for a customer-facing PowerPoint or get clean plan.
compatibility: Requires Python 3.10+ and shell execution. Optional XLSX usage input needs xlsx2csv or openpyxl. Report charts and Excel export use CDN libraries unless supplied locally.
metadata:
  version: "2.4.4"
  sap-clean-core-suite: "clean-core-assistant"
  sap-clean-core-role: "tool"
  sap-clean-core-optional-skills: "clean-core-extensibility, clean-core-general"
allowed-tools: Bash Read Write
---

## Suite relationships and standalone use

This is the ATC dashboard tool in the **Clean Core skills suite**. It runs independently
using its bundled scripts and data; no other skill is required. `clean-core-extensibility`
is an optional expert for remediation guidance, and `clean-core-general` is the optional
central entry point for cross-principle context and the full RISE Dashboard reference.
Only activate an installed, relevant companion when the host supports handoffs. If unavailable,
generate the report normally and explain interpretation gaps without inventing companion content.
Never assume sibling files, a full plugin install, or automatic dependency resolution.
Each skill carries `metadata.version`, synchronized with the plugin's suite release version.

## What this skill does

Parses an SAP ATC findings ZIP export (typically named `atc_findings_*.zip`) and generates
a self-contained **HTML dashboard** the user can open in a browser or share.

---

## How to invoke

The user typically says something like:
- "Analyse this ATC export: `path/to/atc_findings_BC1.zip`"
- "Generate a clean core dashboard from my ATC results"
- "What's our technical debt score?" (then ask for the ZIP if not provided)

---

## Workflow

### Step 1 — Locate the ZIP file

If the user has given a path, use it directly. If not, ask:
> "Please provide the path to your ATC findings ZIP file (e.g. `sources/atc_findings.zip`)."

Resolve the path relative to the current working directory or the skill directory.

### Step 2 — Generate the dashboard

From this skill's directory (the folder containing this SKILL.md,
`skills/clean-core-extensibility-atc-assessment/`), run:

```bash
python3 scripts/generate_dashboard.py <path-to-zip> --out <output-path.html>
```

- `--out` defaults to `atc_dashboard.html`. Suggest a descriptive name based on the
  run title or system (e.g. `atc_dashboard_BC1_CW16.html`).
- `--object-set {rise,broad}` (default `rise`) selects the object-type set used for **all**
  KPI calculations. **`rise` is the default and is aligned with the RISE with SAP Methodology
  Dashboard** (SAP Note 3761018: BDEF, CLAS, INTF, FUNC, FUGR, FUGX, PROG, DDLS, ENHO, SXCI).
  `broad` is an exploratory alternative (adds TABL, DTEL, ENHS, ENHX; drops BDEF, SXCI —
  **not a strict superset**) and is
  **NOT RISE-aligned** — it prints a warning and renders a red banner on the dashboard. Only
  use `broad` when the user explicitly asks to explore beyond the official focus types; the
  default must be used for any RISE-comparable number.
- `--usage <file>` (optional) enriches the dashboard with production execution frequency from
  an AGSCCL_OBJECT export (XLSX, ZIP-containing-XLSX, or pre-converted CSV). Adds a Production
  Usage KPI card, usage dots on object names, a Sort-by-Usage dropdown, and Usage / Last-Used
  columns in All Data. It is **enrichment only** — it never changes the debt/potential score or
  level distribution. Omit it for a standard debt-only dashboard.
- CSV usage input needs no additional dependency. XLSX input requires either the
  `xlsx2csv` command or Python's `openpyxl` package. Missing/invalid usage data is reported
  as a warning and the debt-only report is still generated. Temporary usage files are removed.
- If the script exits with an error (e.g. no `atc_findings_*.xml` in the ZIP), show the
  message to the user and ask for the correct ATC findings export — do not deliver a dashboard.


### Step 3 — Deliver the result

Tell the user:
- Where the HTML file was saved
- Key headline numbers (total score, potential score, number of objects/packages)
- Any notable observations (e.g. one package dominates the score, high % of successor findings)

Offer to open the file or copy the path for them to open in a browser.

---

## Output file

The HTML dashboard is fully self-contained except for Chart.js and SheetJS (loaded from
CDN for the bar chart and Excel export). For a fully offline file, replace the CDN
`<script>` tags with local copies — or simply view it while connected.

The file has six tabs:
1. **Dashboard** — all KPIs, charts, and tables; package and object upgrade summary with clickable
   rows. **Filter by Package** supports substring matching, `*` / `?` wildcards,
   comma-separated terms, **Exact match**, and searchable **Exclude packages**. It recomputes
   scores, findings, levels, usage, upgrade summaries and Level D counts for the subset;
   referenced-SAP-object tables are re-summed and re-ranked. Tables and package-upgrade panels
   respect the filter, and **Show N** counts matching rows. A banner remains visible across tabs;
   **Clear** restores the full view. Fix-Once uses the approximation described below.
2. **Pkg Upgrades** — upgrade-candidate objects per package (only objects that can improve a level)
3. **Obj Upgrades** — upgrade-candidate objects by transition type (D→A, D→C, D→B, C→A, C→B, B→A)
4. **Level D** — every Level D object (≥1 P1 Error), grouped by whether the P1-causing finding has a
   successor: *Without Successor* (manual fix), *Read-Successor Only* (write access whose successor is
   a read-only CDS view), and *With Successor* (migration can potentially clear Level D)
5. **All Data** — full untruncated object, package, and referenced SAP object tables, plus the
   **Include Cross-Reference (Fix-Once Leverage)** table with clickable parent details and Excel
   export. With usage data, objects can be sorted by score, execution frequency, or last-used date.
6. **Methodology & Help** — explains every calculation with real examples from the data

All dashboard lists are dropdown-driven (adjustable row counts) and the caps auto-scale
to the export size so large customers never lose data. Every table with a dropdown also has
a **⬇ Excel** button that exports the visible rows as a real `.xlsx` file.

---

## Calculation rules (summary — full detail in the help tab)

| KPI | Rule |
|---|---|
| **In-scope checks** | `CL_YCM_CC_CHECK_API_USAGE`, `CL_CI_TEST_CRITICAL_STATEMENTS`, `CL_CI_TEST_ADMISSIBLE_ENHANCM` |
| **Technical Debt Score** | P1 × 10 + P2 × 5 + P3 × 1 (per object; summed for packages/total) |
| **DPRCTD_SUC excluded from score** | Findings with message code `DPRCTD_SUC` (deprecated with successor) are **not** counted in P1/P2/P3 — they feed only the Potential Score. All other `_SUC` codes (`SELECT_SUC`, `TC_CLA_SUC`, etc.) are counted normally. Matches RISE Dashboard logic. |
| **Clean Core Level (object)** | Worst finding: P1 → Level D, P2 → Level C, P3 → Level B |
| **Objects without findings** | Not in export; labelled "not assessed here" — not Level A |
| **Potential Score** | Score minus reduction from `_SUC` findings (including `DPRCTD_SUC`): Released successor → 0 pts; Classic API or unknown → 1 pt |
| **FUGR/FUNC counting** | Findings on a function module sub-object (`sub_type=FUNC`) are counted under the individual function module (`sub_name`), not the function group. Other FUGR sub-objects (INCL, etc.) stay under the function group. Matches RISE Dashboard logic. |
| **Composite object key** | Objects are identified by `(obj_name, obj_type)` — same name with different types are counted as distinct objects. Matches RISE Dashboard logic. |
| **Referenced SAP object impact** | Sum of weighted finding points across all custom objects referencing it |
| **Focus object types (`--object-set`)** | Default `rise`: the SAP Note 3761018 set (BDEF, CLAS, INTF, FUNC, FUGR, FUGX, PROG, DDLS, ENHO, SXCI), aligned with the RISE Dashboard. `broad`: adds TABL, DTEL, ENHS, ENHX and drops BDEF, SXCI — **not RISE-aligned**, warning + banner shown. |
| **Fix-Once Leverage** | ABAP includes reported under ≥2 parent objects: `inflated = unique_score × n_parents`, `savings = inflated − unique_score`. A derived estimate; headline Total/Potential scores and levels are **unchanged**. Under package filtering, only includes touching a matched package remain, but their full cross-package savings are retained — **not exact subset savings**. |
| **Production Usage** | AGSCCL_OBJECT enrichment only; active means execution frequency > 0. Zero frequency without a last-used date is **Unknown**, not confirmed unused. |

---

## Cloudification Repository data (for potential score)

The successor classification lookup uses bundled JSON files in `scripts/data/`:
- `objectReleaseInfo_PCELatest.json` — released SAP objects
- `objectClassifications_SAP.json` — classic API / noAPI objects
- `cr_metadata.json` — version record with commit SHA and date

This data is **bundled and refreshed by maintainers via CI**. The skill makes
**no network calls** — dashboard generation is fully offline.

---

## Notes

- All score and level values reflect only objects with at least one in-scope ATC finding.
  Make clear to the user that this is a partial view of the landscape — objects without
  findings could be Level A but are not confirmed here.
- Out-of-scope findings (`CL_CI_TEST_PROGRAM`, `CL_CI_TEST_CUST_MODIFICATIONS`) are counted
  but excluded from calculations; the dashboard shows the excluded count in the run bar.
