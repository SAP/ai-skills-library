# Changelog Support in the "Usage of APIs" ATC Check

**Source:** SAP Note 3758771, Version 8, Released 08.10.2026
Component: BC-DWB-CEX-CCM (ABAP Workbench > Customer Extensions > Custom Code Management Tools)
URL (requires S-User): https://me.sap.com/notes/3758771

---

## Overview

SAP Note 3758771 delivers the **changelog for SAP objects** in the ATC check **"Usage of APIs"**
(`CL_YCM_CC_CHECK_API_USAGE`). This is the mechanism the whitepaper, L300 deck and Level Concept
FAQ describe as *planned* for making Level C ("access internal objects") conditionally clean. With
this note it is available for SAP_BASIS 758 to 816.

The changelog reports when SAP APIs classified as **released API**, **classic API** or
**internal API** are changed in an **incompatible** way. The current focus is **deletions**.

---

## What the Changelog Reports

| Aspect | Content per SAP Note 3758771 |
|---|---|
| Change type | Deletions of objects and their sub-artifacts |
| Object types | Classes, Interfaces, Function modules, CDS views (DDLS) |
| Sub-artifacts | Methods, attributes, types, parameters (of methods and function modules), view fields |
| API classifications covered | Released API, classic API, internal API |
| Finding severity | **Warning** — for both the deleted objects and their deleted sub-artifacts |
| Release coverage | Deletions for **SAP S/4HANA 2023 → SAP S/4HANA 2025** upgrades |

---

## Relation to Clean Core Level C

- **Level C** = use of SAP internal objects; the level concept calls it "conditionally clean when
  applying the changelog for SAP objects". The changelog is now the operational tool for that
  condition: it flags internal objects your custom code uses that are deleted in the target release.
- Changelog findings are **warnings**. In the ATC level mapping used by the RISE with SAP
  Methodology Dashboard (SAP Note 3761018: Priority 2 / Warning = Level C), a changelog finding
  therefore counts as **Level C**, not Level D. This is consistent with the whitepaper statement that
  changelog findings do not automatically demote objects to "not recommended".
- *Inference from the mapping, not stated in Note 3758771:* because the changelog also covers
  deletions in **released** and **classic** APIs, a Classic ABAP custom object whose references
  previously produced no finding or only info messages (Level B per SAP Note 3761018) can receive a
  warning and be counted as Level C once the changelog content is active. Expect Level C counts and the Technical Debt Score
  (5 points per warning) to rise after activation; check affected objects before comparing KPI
  values with earlier runs.

---

## Prerequisites

- A **working "Usage of APIs" check** before implementing the note.
- Recommended: **SAP Note 3752345** (Quick fixes for "Usage of APIs") fully implemented first.
- All prerequisite notes are marked as requirements and are normally pulled in by the Note
  Assistant (see table below).

---

## Activation Steps

Upload the changelog content into the system **where the ATC check runs**:
remote ATC setup → the **central check system**; local ATC setup → the **local ATC system**.

1. Implement SAP Note 3758771.
2. Download the simplification database as described in **SAP Note 3693326** (part 1) — this
   provides the `changelog.zip` file.
3. Run program **`SYCM_API_CLASSIFICATION_MANAGR`** via SE38.
4. Select **"Upload API File"** (Ctrl + F3).
5. In the popup, select **"Changelog"** and confirm.
6. Select the downloaded `changelog.zip`.
7. When the file appears with file type **"Changelog"** in the data sources overview, the
   changelog is active and the "Usage of APIs" check reports changelog findings.

**Updating:** only **one** file of type "Changelog" may exist in the data sources overview. To
update, delete the old file first, then repeat the upload steps.

---

## Prerequisite SAP Notes (SAP_BASIS 758 and 816)

| SAP Note | Title |
|---|---|
| 3565942 | ATC Checks "Usage of APIs" and "Allowed Enhancement Technologies" |
| 3630552 | Classic API Support in ATC Check "Usage of APIs" for Partners |
| 3635743 | Rename ATC Check Category from "3-Tier Model" to "Clean Core" |
| 3637929 | Usage of Classic BAdIs Interfaces Are Reported as Classic API |
| 3638292 | Set Finding Priority of Deprecated APIs to Information |
| 3667257 | "Usage of APIs": Improvements incl. Exception Handling, Checksum Calculation and Others |
| 3675516 | "Usage of APIs": Fetching of Checkable Namespaces in Code Inspector |
| 3710789 | Improvements for ATC Check "Usage of APIs" |
| 3720708 | "Usage of APIs": Corrections for Maintenance Views and SQL Statements |
| 3724651 | Fix Filter in SYCM_API_CLASSIFICATION_MANAGR and Resolve Runtime Errors |
| 3741404 | "Usage of APIs": Find Usages of Database Tables in AMDP Methods |
| 3752345 | Quick Fixes for "Usage of APIs" ATC Check for Clean Core |
| 3766598 | "Usage of APIs": Fixes for Detection of Perform and Import/Exporting from Database Tables |

Correction instructions: 4 (SAP_BASIS).
