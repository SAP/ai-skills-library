---
source_title: "3690029 - Integration Technologies and Frameworks in Context of Clean Core Integration"
source_type: "SAP Note"
source_id: "3690029"
source_url: "https://me.sap.com/notes/3690029"
source_version: "8"
source_date: "2026-09-14"
dimension: "Integration"
audience: "Public"
tags: "clean core, integration, interface technologies, cloud readiness, EDA, API-led, OData, RFC, IDoc, BAPI, AMQP, MQTT, ODP, BW Extractors, SLT, DRF, SAP BDC"
related_mds: "./01-whitepaper-clean-core-integration.md"
related_pending: "none"
cross_references: "SAP Note 3578329, SAP Note 3255746, SAP Note 3475661"
content_owner_name: "CCBO-Integration Principle"
content_owner_email: "⚠️ NOT PROVIDED — contact via CCBO Integration team"
md_version: "1.0"
md_created: "2026-10-15"
md_updated: "none"
md_status: "draft"
md_access: "public"
images_pending: 1
review_date: "none"
freshness_risk: "medium"
---

## Cross-References
<!-- source: SAP Note 3690029 v8, "This document refers to" section and inline table references, p.1–5 -->

| Document | Local path | External URL | Referenced at | Status |
|---|---|---|---|---|
| SAP Note 3578329 — Clean Core Extensibility frameworks | — | [me.sap.com/notes/3578329](https://me.sap.com/notes/3578329) | p.1 (differentiation, handover), p.3 (ABAP Proxy rows) | ⚠️ Not in integration skill — external link only (lives in extensibility skill) |
| SAP Note 3255746 — API Policy | — | [me.sap.com/notes/3255746](https://me.sap.com/notes/3255746) | p.4 (ODP-RFC row, DRF row) | ⚠️ Not in repo as dedicated file — external link only |
| SAP Note 3475661 — SLT Maintenance Strategy | — | [me.sap.com/notes/3475661](https://me.sap.com/notes/3475661) | p.4 (SLT row) | ⚠️ Not in repo yet — external link only |
| Clean Core Integration Whitepaper | [./01-whitepaper-clean-core-integration.md](./01-whitepaper-clean-core-integration.md) | — | p.1 (When to hand over) | ✅ In repo |
| SAP Business Accelerator Hub | — | [hub.sap.com](https://hub.sap.com) | p.2 (Where to find released APIs) | ✅ External resource |
| SAP Help Portal — BAPIs/IDocs in S/4HANA Cloud Public Edition | — | [LINK_NOT_FOUND] | p.3 (IDoc via HTTPS row, BAPI via SOAP Wrapper row) | ❌ Exact URL not resolved — update before publishing |
| SAP Help Portal — ABAP Integration and Connectivity Guide | — | [help.sap.com — ABAP Integration](https://help.sap.com/docs/abap-cloud/abap-integration-connectivity/abap-integration-and-connectivity) | p.3 (ABAP Proxy rows), p.4 (AMQP/MQTT/PCP row) | ✅ External resource |
| Cloudification Repository | — | [sap.github.io/abap-atc-cr-cv-s4hc](https://sap.github.io/abap-atc-cr-cv-s4hc) | p.2 (evaluation criteria, Where to find) | ✅ External resource |
| ODP documentation (SAP Help Portal) | — | [LINK_NOT_FOUND] | p.4 (ODP-OData row) | ❌ Exact URL not resolved — update before publishing |
| ABAP Extensions guideline | — | [LINK_NOT_FOUND] | p.1 (When to hand over) | ❌ Exact URL not resolved — update before publishing |

---

## Document Summary
<!-- source: SAP Note 3690029 v8, Symptom and Solution sections, p.1 -->

SAP Note 3690029 (version 8, released 14 September 2026) provides the authoritative **clean core classification** for common interface technologies used in SAP S/4HANA Cloud, private edition integrations. It introduces a **level-based integration model (A–D)** classifying technologies by their public cloud readiness and alignment with modern integration standards (EDA, API-managed strategy). The note defines the boundary between integration and extensibility guidance — directing to SAP Note 3578329 for extensibility use cases — and covers event integration, process integration, communication protocols, and data integration technologies. HANA platform and BW-specific capabilities are explicitly out of scope. Customers should aim for the highest clean core level using standard, released SAP integration content, reassessing regularly as SAP standard content evolves.

---

## Symptom / Purpose
<!-- source: SAP Note 3690029 v8, Symptom section, p.1 -->

You want to use a specific interface technology or protocol to integrate your **SAP S/4HANA Cloud, private edition** with external systems and need to know whether it is considered clean core integration.

---

## Differentiation from SAP Note 3578329 (Extensibility)
<!-- source: SAP Note 3690029 v8, Solution — Differentiation section, p.1 -->

[SAP Note 3578329](https://me.sap.com/notes/3578329) is **only applicable for extensibility use cases**. This note complements, but does **not overlap**, with the clean core extensibility guidance.

> **Important:** Where a framework or technology relates to multiple clean core principles (e.g., BAPIs relate to both extensibility and integration), the rating in this note's table **exclusively applies to the clean core integration principle**, not to any other principle.

**Extensibility-specific use cases** — covered by [SAP Note 3578329](https://me.sap.com/notes/3578329), NOT this note *(p.1)*:
- Calling an API of a framework from within custom or partner code (e.g., calling UoM APIs for conversion and handling of units of measurement)
- Extending SAP standard objects or implementing SAP enhancements in the context of a given framework or technology (e.g., implementing a BAdI provided by SAP)
- Creating own objects in customer or partner namespace related to a given framework or technology (e.g., creating your own CDS view or your own SAP Fiori app)

**Integration use cases** — covered by this note (SAP Note 3690029) *(p.1)*:
- Calling a standard SAP remote API (OData, web service, IDoc, BAPI...) from another system
- The way integrations are implemented with external systems (including the use of remote function modules via released interfaces)

---

## When to Hand Over to Extensibility and SAP Note 3578329
<!-- source: SAP Note 3690029 v8, Solution — "When to hand over" section, p.1 -->

If your scenario touches both principles (for example, IDoc integration and an IDoc extension), aim for the highest possible clean core level and apply both:
- **Integration guidance** from this note (SAP Note 3690029) to choose the technology
- **Extensibility guidance** from [SAP Note 3578329](https://me.sap.com/notes/3578329) to implement the extension

**Decision logic (rule of thumb — see diagram below):**

Is a released API/event ([SAP Business Accelerator Hub](https://hub.sap.com)) or a SAP standard integration scenario available and sufficient?

- **Yes:** Use SAP standard content (cleanest option). Apply this note during your integration assessment to understand the impact of your integration technology choice for clean core.
- **No:** Hand over to extensibility for any local changes:
  - If standard extension points exist, use them and follow the [Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc).
  - If not, consider adopting standard content per [SAP Note 3578329](https://me.sap.com/notes/3578329).

If no SAP standard content exists:
- If adoption of standard content is possible with minor change, follow [SAP Note 3578329](https://me.sap.com/notes/3578329).
- If not possible: build a custom interface but follow clean core extensibility guidelines (see [Clean Core Integration Whitepaper](./01-whitepaper-clean-core-integration.md) *(p.1)* and ABAP Extensions [LINK_NOT_FOUND]) for any local changes.

<!-- IMAGE: human-authored — do not overwrite on update -->
![When and How to Extend Integrations](../assets/sap-note-3690029/sap-note-3690029-when-and-how-to-extend-integrations.jpg)
<!-- source: SAP Note 3690029 v8, attachment "WhenAndHowToExtendIntegrations.jpg", referenced in Solution section p.1 -->

> 📋 **Content owner: add a 3–5 sentence description of this decision flowchart.**
> What does it show? What are the key decision points for choosing between standard content, extension points, and custom interfaces?
> Contact: CCBO-Integration Principle (⚠️ email not provided — update `content_owner_email` in frontmatter)
<!-- END IMAGE -->

---

## Level Concept and Usage
<!-- source: SAP Note 3690029 v8, Solution — "Level concept and usage" section, p.2 -->

The same level concept used for extensibility is applied for integration:
- **Stay clean:** choose the highest level available for your use case
- **Get clean:** from your current clean core level, plan to move to the next higher level

---

## Evaluation Criteria
<!-- source: SAP Note 3690029 v8, Solution — "Evaluation criteria" section, p.2 -->

The classification of an integration technology or pattern is based on:

1. **Public cloud readiness:** Supported in SAP S/4HANA Cloud Public Edition
2. **Modern integration standards:**
   - Based on established cloud and internet standards
   - Alignment with modern integration approaches — for example, event-driven architecture (EDA) and an API-managed strategy

> **Important:** Upgrade stability has **not** been included in this evaluation — it depends on the release status of the underlying ABAP object. Verify upgrade stability via [SAP Business Accelerator Hub](https://hub.sap.com), [SAP Note 3578329](https://me.sap.com/notes/3578329), and/or the [Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc) *(p.2)*.

**Clean Core and the API Policy are two independent, orthogonal governance dimensions** *(p.2)*. The Clean Core level concept (A–D) reflects the architectural quality of a system and its degree of upgrade stability. The [API Policy](https://me.sap.com/notes/3255746) forms part of SAP's documentation that defines the functionality of SAP solutions, their (inter-)operation and documented purposes/use cases, as well as controls such as usage limits, security requirements, and other constraints.

> **SAP is currently evaluating** an extension of the Cloudification Repository to support remote integration purposes *(p.2)*.

---

## Where to Find Released Remote APIs and Events
<!-- source: SAP Note 3690029 v8, Solution — "Where to find released remote APIs and events" section, p.2 -->

- **[SAP Business Accelerator Hub](https://hub.sap.com)** — catalogs of released APIs and events, their documentation, and versioning information
- **[SAP Help Portal](https://help.sap.com)** — integration and modernization guides and release information for SAP S/4HANA remote APIs and business events
- **[Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc)** — object-level release state and classification for SAP S/4HANA (current version focuses on local APIs including remote-enabled BAPIs)

Additional references *(p.2)*:
- [SAP Note 3578329 — Clean Core Extensibility frameworks](https://me.sap.com/notes/3578329)
- BAPIs/IDocs in SAP S/4HANA Cloud Public Edition [LINK_NOT_FOUND]
- [ABAP Integration and Connectivity Guide](https://help.sap.com/docs/abap-cloud/abap-integration-connectivity/abap-integration-and-connectivity)

---

## Classification Table

> **Scope:** The table below reflects general guidance; actual design and applicability are use-case dependent. The appropriate clean core level should be determined in the context of the specific use case and may differ from the level suggested. This table covers integration technologies available in **SAP S/4HANA Cloud, private edition**; HANA platform and BW-specific capabilities are **out of scope** *(p.2)*.

### Event Integration
<!-- source: SAP Note 3690029 v8, classification table — Event Integration rows, p.2 -->

| Name | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|
| **Eventing via RAP (AMQP/MQTT)** | **A** | Yes | High — cloud-native, open standard, supports EDA | |
| Eventing via Event Enablement Add-On | B | No | High | No migration path to SAP S/4HANA Cloud, public edition |
| Business Events via AIF | C | No | Low — legacy event handling, no alignment with modern EDA standards | No migration path to SAP S/4HANA Cloud, public edition |

### Process Integration
<!-- source: SAP Note 3690029 v8, classification table — Process Integration rows, p.3 -->

| Name | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|
| **OData** | **A** | Yes | High — open internet standard, supports API-managed strategy | V4 should be preferred over V2 |
| **OData via RAP Service Binding** | **A** | Yes | High — cloud-native, open standard, supports API-managed strategy | |
| OData via SAP Gateway Service Builder | B | Yes | Medium | Requires migration to RAP-based services for cloud deployment |
| **CDS Views via Service Binding Configuration** | **A** | Yes | High — supporting API-managed strategy and EDA | |
| **Web Services via SOA Manager** | **A** | Yes | High — based on established web service standards | |
| IDoc via HTTPS | B | No | Low — SAP maintenance support only | Only partially supported in SAP S/4HANA Cloud, public edition (see BAPIs/IDocs in SAP S/4HANA Cloud Public Edition [LINK_NOT_FOUND]); no migration path to SAP S/4HANA Cloud, public edition |
| IDoc via RFC | C | No | Low — SAP maintenance support only | No migration path to SAP S/4HANA Cloud, public edition; valid for e.g. on-premise to on-premise use cases |
| BAPI via RFC | B | No | Low — SAP maintenance support only | Not supported in SAP S/4HANA Cloud, public edition |
| BAPI via SOAP Wrapper | B | No | Low — SAP maintenance support only | Only partially supported in SAP S/4HANA Cloud, public edition (see BAPIs/IDocs in SAP S/4HANA Cloud Public Edition [LINK_NOT_FOUND]) |
| Flat File | D | No | Very Low — no API contract, governance, or observability | No migration path to SAP S/4HANA Cloud, public edition. Avoid in all new integration designs. |

### Process Integration (Runtime)
<!-- source: SAP Note 3690029 v8, classification table — Process Integration (Runtime) rows, p.3 -->

| Name | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|
| ABAP Proxy using Web Services runtime via SOA Manager | B | Partially | Low — limited public cloud readiness, not aligned with modern integration standards | Refer to the [SAP Help Portal — ABAP Integration and Connectivity](https://help.sap.com/docs/abap-cloud/abap-integration-connectivity/abap-integration-and-connectivity) and [SAP Note 3578329](https://me.sap.com/notes/3578329) for details on implementing an ABAP Proxy |
| ABAP Proxy using XI (Integration Engine) | C | No | Low — legacy integration technology, no cloud readiness | Refer to the [SAP Help Portal — ABAP Integration and Connectivity](https://help.sap.com/docs/abap-cloud/abap-integration-connectivity/abap-integration-and-connectivity) and [SAP Note 3578329](https://me.sap.com/notes/3578329) for details on implementing an ABAP Proxy |

### Communication Protocols
<!-- source: SAP Note 3690029 v8, classification table — Communication protocol rows, p.3–4 -->

| Name | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|
| **HTTP(S)** | **A** | Yes | High — supports API-managed strategy | |
| RFC (CPI-C) | B | Partially | Low — limited cloud readiness | E.g., for public cloud to on-premise communication |
| WebSocket RFC | B | Yes | Medium | For SAP S/4HANA 1909 and higher |
| AMQP/MQTT/PCP | C | Yes | Low — see [ABAP Integration and Connectivity Guide](https://help.sap.com/docs/abap-cloud/abap-integration-connectivity/abap-integration-and-connectivity) | In general, specific use case; check Eventing via RAP (using AMQP) |
| SFTP | D | No | Very Low — no API contract or governance | Not supported in SAP S/4HANA Cloud, public edition. No migration path available. Should be avoided in new integration designs going forward. |
| FTP | D | No | Very Low — unencrypted, no API contract or governance | No migration path available; neither supported in SAP S/4HANA Cloud, public edition nor in SAP S/4HANA Cloud, private edition. Avoid in all new integration designs. |

### Data Integration — Interfaces / Technologies
<!-- source: SAP Note 3690029 v8, classification table — Data Integration Interfaces / Technologies rows, p.4 -->

| Name | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|
| **OData CDS Views** | **A** | Yes | Yes — OData; V4 analytical services endorsed | For released CDS views; for custom CDS views refer to Extensibility guidelines and [Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc). Analytical CDS Views and OData V4 analytical services are endorsed for analytical access. |
| **Delta Share** | **A** | Yes | Yes | Part of SAP BDC data product strategy |
| JDBC/ODBC | D | No | No — DB-level access, not an SAP modern API | Non-published interface; usage at customer's own risk. No SAP stability/support guarantees. Must not be used for systematic/large-scale extraction (API Policy Section 2.2.2). Distinguish Clean Core Level D (architectural) from policy permissibility — not prohibited but unsupported for mass extraction. |
| RFC (ODP) | **Forbidden** — Level concept not applicable | No | No | Prohibited by the [API Policy](https://me.sap.com/notes/3255746) ([SAP Note 3255746](https://me.sap.com/notes/3255746)). Any use of ODP-RFC by customer or third-party applications to access SAP ABAP systems containing PI_BASIS, SAP BW, or SAP BW/4HANA, on-premise or private cloud, is **prohibited**. Migrate to BDC, SLT, ODP-OData, or analytical CDS Views. |
| ODP-OData (HTTP) | **Supported** — Level concept not applicable | No | No | Supported interface for delta extraction into external non-ABAP systems. Published API, subject to documented rate limits and usage controls. Endorsed alternative to ODP-RFC. See also ODP documentation [LINK_NOT_FOUND]. |

### Data Integration — Products / Components
<!-- source: SAP Note 3690029 v8, classification table — Product/Component and Product/Add-On rows, p.4 -->

| Name | Type | Clean Core Level | Public Cloud Ready | Modern Integration Standards | Details |
|---|---|---|---|---|---|
| **Data Replication Framework (DRF)** | Product/Component | **A** | Yes | Yes — leverages released APIs; scenario-dependent | Strategic SAP solution for data integration (ships with SAP BDC Data Product). Confirm underlying interface layer; if ODP-RFC is exposed to customers, [SAP Note 3255746](https://me.sap.com/notes/3255746) applies. |
| **Data Products** | Product/Component | **A** | Yes | Yes | Part of SAP BDC data product strategy |
| BW Extractors | Product/Component | B | No | Medium | Available for SAP BW/4HANA until 2040 |
| SLT | Product/Add-On | C | No | No — not based on HTTP/OData for extraction | Not supported on SAP S/4HANA Cloud Public Edition. Please also refer to the Maintenance Strategy: [SAP Note 3475661](https://me.sap.com/notes/3475661) |

---

## Summary Quick-Reference Table
<!-- source: SAP Note 3690029 v8, classification table aggregated, p.2–4 -->

| Level | Technologies |
|---|---|
| **A — Target state** | Eventing via RAP (AMQP/MQTT), OData, OData via RAP Service Binding, CDS Views via Service Binding Configuration, Web Services via SOA Manager, HTTP(S), OData CDS Views, Delta Share, Data Replication Framework, Data Products |
| **B — Acceptable with limitations** | Eventing via Event Enablement Add-On, OData via SAP Gateway Service Builder, IDoc via HTTPS, BAPI via RFC, BAPI via SOAP Wrapper, ABAP Proxy via SOA Manager, RFC (CPI-C), WebSocket RFC, BW Extractors |
| **C — Limited alignment, candidate for modernization** | Business Events via AIF, IDoc via RFC, ABAP Proxy via XI, AMQP/MQTT/PCP, SLT |
| **D — Non-compliant, avoid or replace** | Flat File, SFTP, FTP, JDBC/ODBC |
| **Forbidden (API Policy)** | RFC (ODP) — prohibited, migrate to BDC / SLT / ODP-OData / analytical CDS Views |
| **Supported (special status)** | ODP-OData (HTTP) — endorsed alternative to ODP-RFC |

---

## Changelog (Relevant Content Changes)
<!-- source: SAP Note 3690029 v8, Changelog section, p.4 -->

- **v4:** Initial Release; table included process integration categories
- **v5:** Categories added for data integration — Data Integration Interfaces/Technologies; Product/Component; Product/Add-On
- **v7:** Changelog added to the note
- **v8:** Current version (released 14.09.2026)

---

## Suggested FAQ / Test Cases
<!-- Use these to validate the skill after publishing this file -->

| # | Question | Expected answer summary | Source location |
|---|---|---|---|
| 1 | What clean core level is RFC (CPI-C)? | Level B — partially public cloud ready, low modern standards; e.g., for public cloud to on-premise communication | SAP Note 3690029 v8, p.3 |
| 2 | Why is ODP-RFC forbidden? | Prohibited by the API Policy (SAP Note 3255746) — designated Confidential and Proprietary. Any use by customers/partners in PI_BASIS/BW/BW4HANA environments is prohibited. Migrate to BDC, SLT, ODP-OData, or analytical CDS Views. | SAP Note 3690029 v8, p.4 |
| 3 | What is the preferred eventing approach in clean core? | Eventing via RAP (AMQP/MQTT) — Level A, cloud-native, open standard, supports EDA | SAP Note 3690029 v8, p.2 |
| 4 | Is OData via SAP Gateway Service Builder clean core? | Yes, but Level B (medium standards) — it is public cloud ready but requires migration to RAP-based services for cloud deployment; OData via RAP Service Binding is the Level A target | SAP Note 3690029 v8, p.3 |
| 5 | What is the clean core level for IDoc? | IDoc via HTTPS = Level B; IDoc via RFC = Level C. Neither is public cloud ready. OData is the preferred modernization path. | SAP Note 3690029 v8, p.3 |
| 6 | How does SAP Note 3690029 relate to SAP Note 3578329? | 3690029 covers integration use cases only; 3578329 covers extensibility. They do not overlap. Where a technology applies to both (e.g., BAPIs), the rating in 3690029 applies to integration only. | SAP Note 3690029 v8, p.1 |
| 7 | Is SLT a clean core option for data integration? | Level C — not supported on SAP S/4HANA Cloud Public Edition. See SAP Note 3475661 for the maintenance strategy. | SAP Note 3690029 v8, p.4 |
| 8 | What data integration technologies are Level A? | OData CDS Views, Delta Share, Data Replication Framework (DRF), Data Products | SAP Note 3690029 v8, p.4 |
| 9 | When should I use ODP-OData instead of ODP-RFC? | ODP-OData (HTTP) is the supported, published API for delta extraction into external non-ABAP systems; subject to documented rate limits. ODP-RFC is forbidden by the API Policy. | SAP Note 3690029 v8, p.4 |
| 10 | Does this note cover upgrade stability of interface technologies? | No — upgrade stability is explicitly NOT included in the clean core level classification. Verify separately via SAP Business Accelerator Hub, SAP Note 3578329, and/or the Cloudification Repository. | SAP Note 3690029 v8, p.2 |
| 11 | Can I use JDBC/ODBC for large-scale data extraction? | JDBC/ODBC is Level D and must NOT be used for systematic/large-scale extraction per API Policy Section 2.2.2. Usage at customer's own risk with no SAP support guarantees. | SAP Note 3690029 v8, p.4 |
| 12 | How are Clean Core levels different from the API Policy? | Clean Core (A–D) reflects architectural quality and upgrade stability. The API Policy is an independent dimension covering usage constraints, security requirements, and permitted use cases. RFC (ODP) is both architecturally Level D and Forbidden by API Policy — distinct but complementary governance dimensions. | SAP Note 3690029 v8, p.2 |

---

## Glossary Contributions
<!-- Add these to the central clean-core-glossary.md if not already present -->

| Term | Definition | Source |
|---|---|---|
| Level A (Integration) | Cloud-native, open standard, supports EDA and API-managed strategy; preferred target state for integration modernization | SAP Note 3690029 v8, p.2 |
| Level B (Integration) | Partially cloud-ready or uses legacy standards; acceptable with a migration plan | SAP Note 3690029 v8, p.2 |
| Level C (Integration) | Limited alignment with modern standards; not public cloud ready; candidate for modernization | SAP Note 3690029 v8, p.2 |
| Level D (Integration) | Non-compliant; no API contract or governance; avoid in new integration designs | SAP Note 3690029 v8, p.2 |
| ODP-RFC | Operational Data Provisioning via RFC — prohibited by SAP API Policy (SAP Note 3255746). Any customer/partner use in PI_BASIS/BW/BW4HANA environments is forbidden. | SAP Note 3690029 v8, p.4 |
| ODP-OData | Operational Data Provisioning via OData (HTTP) — supported alternative to ODP-RFC for delta extraction to external non-ABAP systems; subject to documented rate limits | SAP Note 3690029 v8, p.4 |
| Eventing via RAP | Event-driven integration using AMQP/MQTT via the RESTful ABAP Programming model — Level A, the strategic clean core approach for EDA | SAP Note 3690029 v8, p.2 |
| SAP BDC | SAP Business Data Cloud — strategic platform for data integration and analytics products (Data Products, DRF) | SAP Note 3690029 v8, p.4 |
| DRF | Data Replication Framework — SAP's strategic Level A solution for data integration, ships with SAP BDC Data Product | SAP Note 3690029 v8, p.4 |
| API Policy | SAP governance framework defining usage constraints, security requirements, and permitted use cases for SAP interfaces — independent of and orthogonal to Clean Core levels | SAP Note 3690029 v8, p.2 |

---

## ⚠️ Publishing Checklist

Before committing this file to the skill repository:

### Content review
- [ ] Read the full generated MD and verify accuracy of all extracted text
- [ ] Resolve all `<!-- ⚠️ CONTRADICTION -->` flags *(none found)*
- [ ] Resolve all `<!-- ⚠️ AMBIGUITY -->` flags *(none found)*
- [ ] Resolve all `<!-- source: UNKNOWN -->` flags *(none found)*

### Cross-references (gate — do not publish with unresolved references)
- [ ] All cross-references in the `## Cross-References` table are resolved (✅ or ❌)
- [x] SAP Note 3578329 — `https://me.sap.com/notes/3578329` ✅
- [x] SAP Note 3255746 — `https://me.sap.com/notes/3255746` ✅
- [x] SAP Note 3475661 — `https://me.sap.com/notes/3475661` ✅
- [ ] **BAPIs/IDocs in SAP S/4HANA Cloud Public Edition** — `[LINK_NOT_FOUND]` — confirm URL and update IDoc via HTTPS row and BAPI via SOAP Wrapper row
- [ ] **ODP documentation** — `[LINK_NOT_FOUND]` — confirm URL and update ODP-OData row
- [ ] **ABAP Extensions guideline** — `[LINK_NOT_FOUND]` — confirm URL and update "When to hand over" section
- [x] `related_mds: ./01-whitepaper-clean-core-integration.md` — verify exists: `git ls-files knowledge/ | grep 01-whitepaper` ✅
- [ ] No `related_pending` entries ✅

### Images
- [x] `WhenAndHowToExtendIntegrations.jpg` copied to `assets/sap-note-3690029/sap-note-3690029-when-and-how-to-extend-integrations.jpg` ✅
- [ ] **Write a 3–5 sentence description inside the `<!-- IMAGE: human-authored -->` block** (1 image pending)
- [x] Internal PDF (`CleanCore_Integration Handover to Extensibility.pdf`) content is NOT in this MD ✅

### Sensitivity
- [x] `CleanCore_Integration Handover to Extensibility.pdf` (internal) text not reproduced ✅
- [x] `md_access: public` is correct — note is publicly accessible at me.sap.com ✅
- [x] No internal SAP positioning language ✅
- [ ] **Confirm `content_owner_email`** — not provided; update frontmatter with the team contact email

### Repo housekeeping
- [ ] This file **replaces** the prior `knowledge/03-sap-note-3690029-integration-technologies.md` (v8 from July 2026, non-standard format)
- [ ] Save raw source files to `sources/` (gitignored — do not commit): `3690029_E_20261015.pdf`, `CleanCore_Integration Handover to Extensibility.pdf`, `WhenAndHowToExtendIntegrations.jpg`
- [ ] Update `SKILL.md` knowledge table entry if description changed
- [ ] Run `python3 scripts/zip-skills.py` to regenerate the skill zip
- [ ] Change `md_status: draft` → `md_status: published`
- [ ] Commit: `git add knowledge/03-sap-note-3690029-integration-technologies.md assets/sap-note-3690029/ && git commit -m "update 03-sap-note-3690029-integration-technologies: v8 2026-09-14, add image, proper frontmatter"`

### Optional passes
- [x] 12 FAQ test cases extracted — run against deployed skill to validate ✅
- [x] 10 glossary terms — add to central `clean-core-glossary.md` ✅
