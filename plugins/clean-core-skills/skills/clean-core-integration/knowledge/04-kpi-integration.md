---
source_title: "Clean Core Measurement Framework – KPIs (Integration)"
source_type: "KPI Deck"
source_id: "SAP1222195"
source_url: "https://d.dam.sap.com/a/XbqgDc4?rc=10&doi=SAP1240359"
source_version: "1.3"
source_date: "2026-01-01"
dimension: "Integration"
audience: "Public"
tags: "KPI, measurement, upgrade stability, operational risk, innovation adoption, agile decision-making, ISA-M, ISAM, SAP Integration Suite, SAP Cloud ALM, AIF, SAP Readiness Check, SAP Signavio, SAP LeanIX, SAP Datasphere, SAP Business Data Cloud, SAP MDI, TCO, TDC"
related_mds: "./05-governance-maturity-integration.md"
related_pending: "00-l2-deck-clean-core.md"
cross_references: "Clean Core L2 Deck, Clean Core Governance & Maturity Deck, SAP Business Accelerator Hub"
content_owner_name: "CCBO - Integration Principle"
content_owner_email: "p.saeedfar@sap.com"
md_version: "2.0"
md_created: "2026-10-15"
md_updated: "2026-10-15"
md_status: "draft"
md_access: "public"
images_pending: 2
review_date: "none"
freshness_risk: "high"
---

## Cross-References

| Document | Local path | External URL | Referenced at | Status |
|---|---|---|---|---|
| Clean Core Governance & Maturity Deck | [./05-governance-maturity-integration.md](./05-governance-maturity-integration.md) | — | slide 2 | ✅ In repo |
| Clean Core L2 Deck | — | — | slide 2 | 🔲 [PENDING: 00-l2-deck-clean-core.md] — file not yet created |
| SAP Business Accelerator Hub | — | [api.sap.com](https://api.sap.com) | slides 16, 21 | ⚠️ External link only |

---

## Document Summary
<!-- source: slide 2 -->

This deck provides detailed guidance on the recommended KPIs for measuring Clean Core integration adherence. It builds on the [Clean Core Governance & Maturity Deck](./05-governance-maturity-integration.md) and the [PENDING: Clean Core L2 Deck] *(slide 2)* by introducing specific KPI definitions, calculation methodologies, supporting tools, measurement cadences, and prerequisites. The target audience is installed-base customers interested in adopting SAP Business Suite on a clean core basis. The deck is an integral part of the Clean Core Measurement Framework, where governance and maturity adoption are expected to drive continuous improvement in KPI performance.

**Deck structure:**
- Slides 1–10: Introduction — what is a clean core, the measurement framework, guiding principles for KPIs, glossary
- Slides 11–24: Integration dimension — business context, KPI categories at a glance, and per-KPI calculation detail

---

## Part 1: The Clean Core Measurement Framework

### What Is Clean Core?
<!-- source: slide 4 -->

Clean Core is a set of guiding principles designed to support continuous business transformation. Rather than relying on heavy customization, Clean Core focuses on designing ERP systems that are agile, innovative, and efficient.

> **Speaker notes (slide 4):**
> Clean Core is a set of guiding principles designed to support continuous business transformation. Rather than relying on heavy customization, Clean Core focuses on designing ERP systems that are agile, innovative and efficient. Clean Core consists of 5 principles: processes, extensions, integration, data and operations.

---

### The Five Clean Core Guiding Principles
<!-- source: slide 5 -->

| Principle | Core idea |
|---|---|
| **Processes** | Keep competitiveness while reducing complexity |
| **Extensibility** | Decouple extensions from the standard core |
| **Integration** | Keep the system landscape reliable and flexible |
| **Data** | Control data according to the latest standards |
| **Operations** | Keep operations effective and efficient |

---

### How to Measure Clean Core
<!-- source: slide 7 -->

The Clean Core Measurement Framework enables customers to advance toward a clean core by assessing their governance and maturity, defining concrete actions, and continuously tracking their success using KPIs.

The framework has two complementary components:

1. **Governance & Maturity assessment** — evaluates tooling, governance, and know-how required to get and stay clean. Determines the current Clean Core score per dimension. Can be done before, during, or after transformation. See [Clean Core Governance & Maturity](./05-governance-maturity-integration.md) for the integration dimension.

2. **KPIs** — measure clean-core adherence during a project or during the operation phase. Derived from analysing system data or collected data points. All KPIs that can be automated will be visible in the RISE with SAP Methodology Dashboard.

> **Speaker notes (slide 7):**
> The KPIs measure clean-core adherence during a project or during the operation phase. They are derived from analysing system data or data points collected. All KPIs that can be automated will be made visible in the RISE with SAP Methodology Dashboard.
> The Governance and Maturity approach provides recommendations regarding tooling, governance, and know-how required to get and stay clean. It determines the current clean core score for each clean core dimension. A target score can also be determined based on the customer's ambition and strategic objectives.

---

### How to Use This Deck — Guidelines for KPIs
<!-- source: slide 8 -->

- This deck presents a **selection of Clean Core KPIs recommended by SAP** to measure progress across the five Clean Core principles — a foundational reference for clean core conversations, especially with executive stakeholders (CIOs and COOs).
- Depending on a customer's specific context and strategic goals, additional KPIs may be considered.
- The measurement of clean core metrics and KPIs leverages the clean core integrated toolchain where applicable, alongside other reports and tools.
- KPIs and metrics **vary in automation maturity**. SAP is progressively integrating automated collection into the RISE with SAP Methodology Dashboard based on technical feasibility.
- For each clean core principle, SAP has defined value drivers across **four categories**:
  - **Strategy enablement** — how the principle supports the customer's strategic objectives
  - **Risk mitigation** — benefits from embracing the principle from a risk-reduction perspective
  - **Business value** — business benefits achievable by adhering to a specific principle
  - **IT spend effectiveness (TCO)** — optimization of TCO expected if a customer embraces the principles
- Benefits are classified as either **quantifiable (Q)** or **not-quantifiable (NQ)**.
- Each KPI slide outlines: objective, calculation details, supporting tools, cadence, and prerequisites.

> **Speaker notes (slide 8):**
> Strategy enablement reflects how the clean core principle supports the strategic objectives of the customer. Risk mitigation addresses the benefits of embracing a clean core principle from the perspective of reducing operational risk. Business value refers to what business benefits a customer can achieve by adhering to a specific clean core principle. IT spend effectiveness (TCO) translates into optimization of the TCO achieved/expected if a customer embraces the clean core principles.

---

### RISE with SAP Methodology Dashboard
<!-- source: slide 9 -->

The RISE with SAP Methodology Dashboard is designed to support customers on their transformation journey to a clean core landscape. It is a comprehensive set of dashboards to track and monitor status, gather insights, and provide recommendations for transformation projects.

<!-- IMAGE: human-authored — do not overwrite on update -->
![RISE with SAP Methodology Dashboard — Overview](../assets/kpi-integration/kpi-slide09-rise-dashboard-overview.png)
<!-- source: slide 9 -->

> 📋 **Content owner: add a 3–5 sentence description of this dashboard screenshot.**
> What views or metrics does it show? How does a customer navigate it?
> Contact: CCBO - Integration Principle (p.saeedfar@sap.com)
<!-- END IMAGE -->

<!-- IMAGE: human-authored — do not overwrite on update -->
![RISE with SAP Methodology Dashboard — System View example](../assets/kpi-integration/kpi-slide09-rise-dashboard-system-view.png)
<!-- source: slide 9 -->

> 📋 **Content owner: add a 3–5 sentence description of this System View dashboard screenshot.**
> What extensions or integration data does it display? How is it used in practice?
> Contact: CCBO - Integration Principle (p.saeedfar@sap.com)
<!-- END IMAGE -->

---

### Glossary of Terms
<!-- source: slide 10 -->

| Term | Definition | Example |
|---|---|---|
| **Metric** | A quantifiable measure used to track and assess the status of a specific process or activity. Not always tied to strategic goals. | "Number of custom objects", "Custom software lines of code (SLOC)" |
| **KPI (Key Performance Indicator)** | A specific type of metric directly linked to strategic objectives, used to evaluate performance against defined goals. | Fit-to-Standard (%) — if an organization sets a >90% target, this KPI measures degree of achievement |
| **Value driver** | An activity or capability that contributes measurable value across one or more of four categories: business value, IT spend effectiveness (TCO), risk mitigation, and strategy enablement | "Improve process efficiency by increasing fit-to-standard (%)" |

**Key distinction:** All KPIs are metrics, but not all metrics are KPIs. Metrics cover a wide range of data points; KPIs focus on the most important indicators of success aligned with strategic objectives *(slide 10)*.

---

## Part 2: Integration KPIs

### Clean Core Context — Integration
<!-- source: slide 12 -->

#### Expected Customer Benefits

<!-- source: slide 12 -->
| Benefit type | Specific benefit | Quantified? |
|---|---|---|
| Strategy enablement | Enable incremental revenue opportunities through faster integration | NQ |
| Strategy enablement | Increase business agility through easier, faster, and lower-cost upgrades | NQ |
| Strategy enablement | Improve readiness for M&A and divestitures | NQ |
| Business value | Improve adoption of future innovations | NQ |
| Risk mitigation | Improve regulatory compliance | NQ |
| Risk mitigation | Reduce cybersecurity risks | — |
| Risk mitigation | Reduce operational risks | — |
| IT spend effectiveness (TCO) | Reduce cost to build integrations | Q |
| IT spend effectiveness (TCO) | Reduce cycle time to build integrations | NQ |
| IT spend effectiveness (TCO) | Reduce cost to maintain integrations | Q |
| IT spend effectiveness (TCO) | Reduce cost of upgrades | Q |

<!-- ⚠️ AMBIGUITY: Q/NQ markers for "Reduce cybersecurity risks" and "Reduce operational risks" are not present in the extracted text from slide 12. These may be color-coded in the visual. Content owner must confirm Q/NQ classification for both items before publishing. -->

#### What Clean Core Integration Achieves
<!-- source: slide 12 -->

- Boost integration stability during upgrades by leveraging SAP standard interfaces in SAP S/4HANA, while reducing custom development to lower TCD and TCO
- Increase agility and enable faster adoption of SAP innovations, while lowering costs
- Reduce operational risk and minimize business disruptions through robust integration monitoring, and build confidence in end-to-end processes
- Accelerate time-to-value by adopting modern integration architecture, enabling rapid adoption of SAP innovations and enhancing organizational agility and competitiveness
- Gain real-time visibility with an integrated toolchain, accelerating decision-making speed and accuracy

#### Clean Core Integration Guidance (What to Do)
<!-- source: slide 12 -->

- Use SAP-managed interface technologies and integration content
- Establish a central and automated interface and integration monitoring system for end-to-end visibility and alert notifications, with expert tool guidance for SAP S/4HANA interfaces and integration flows on SAP Integration Suite
- Build a resilient, flexible, and future-proof integration architecture by leveraging modern SAP integration technologies and approaches
- Leverage the integrated toolchain for faster integration requirement assessment and decision-making

---

### Integration KPI Categories at a Glance
<!-- source: slide 13 -->

Four KPI categories measure clean core integration adherence:

| KPI Category | Focus | Executive perspective |
|---|---|---|
| **Upgrade stability** | Ratio of interface technologies adhering to clean core principles vs. total active interfaces | CIO: "I need a comprehensive overview of our integration architecture." |
| **Operational risk** | Central monitoring coverage using SAP AIF and SAP Cloud ALM | COO: "I am responsible for ensuring that end-to-end business processes run seamlessly and without disruption." |
| **Innovation adoption** | Extent to which modern SAP integration tools and technologies are in active use | CTO: "I am responsible for ensuring that our integration architecture remains agile and resilient to future changes." |
| **Agile decision-making and operational risk** | Whether the integrated toolchain is used for agile, transparent decision-making in integration projects | CIO: "I need to understand the extent of customizations within my organization's systems and their impact on stability." |

---

### How to Achieve Clean Integrations — Governance Context
<!-- source: slide 14 (speaker notes) -->

> **Speaker notes (slide 14):**

**Integration Architecture:** Customers must align their integration architecture with product availability and the evolution of technology to be future-proofed and cloud ready. This includes replacing legacy systems and considering the enterprise future system landscape. A target architecture/roadmap defined for the upcoming 5–10 years is crucial.

**Integration Governance Framework:** Having defined Clean Core Principles and Guidelines, an Integration Governance Framework ensures those principles and guidelines are followed in a structured and consistent way. An Integration Assessment methodology (e.g., SAP ISA-M) ensures a structured approach for defining the integration strategy.

**Integration Landscape:** With current best technologies, customers can assure scalability and flexibility within their integration landscape. Only when using modern integration technologies can enterprises stay innovative and react fast on new challenges and requirements. Defining specific integration patterns using these integration tools is crucial.

**Enablement Journey:** Customers should have established a structured learning, training, and upskilling plan for their integration teams to ensure they are equipped with the necessary skills, tools, and best practices to support SAP integrations effectively.

**Integration Foundation:** A lifecycle plan is needed to mitigate the risk of obsolete or non-compliant integrations, which block innovation, increase operational risks, and make adherence to clean core difficult.

**Integration Repository:** Establishing an Integration Repository provides clear visibility of the existing integration landscape, enabling an efficient migration/transformation plan towards a cleaner core.

**Integration Operations:** Consistent governance, standardized processes, and efficient monitoring ensure running integrations at any time and reduce technical debts.

---

### Integration KPIs Overview — Complete Table
<!-- source: slide 15 -->

| KPI category | KPI | Metric | Measurement tool |
|---|---|---|---|
| **Upgrade stability** | Usage of clean interface technologies for process integration ² | % of standard interfaces used; % of traditional interfaces used; % of custom interfaces used | SAP S/4HANA, SAP Readiness Check |
| **Upgrade stability** | Usage of clean interface technologies for data integration ¹ | % of standard data extractors used; % of traditional data extractors used; % of custom data extractors used | SAP S/4HANA, SAP Readiness Check |
| **Operational risks** | Expert tool monitoring coverage | % of centrally monitored interfaces using SAP Application Interface Framework | SAP Application Interface Framework message monitoring |
| **Operational risks** | End-to-end integration monitoring coverage using SAP Cloud ALM | Capability of centrally monitoring integration flows using SAP Cloud ALM | SAP Cloud ALM for operations (integration and exception monitoring) |
| **Innovation adoption** | Adopting modern integration technologies | % of activated and used SAP integration technologies | SAP BTP (SAP Integration Suite, SAP Integration Suite AEM, SAP MDI, SAP Datasphere, SAP Business Data Cloud) |
| **Agile decision-making and operational risks** | Capture interface documentation lifecycle | Average adoption of integrated toolchain for integration requirement process | SAP Signavio, SAP LeanIX, SAP Cloud ALM, SAP Integration Suite |

¹ *For SAP to non-SAP data integration scenarios and custom integration only*  
² *Referring to interfaces where there is no SAP standard integration content leveraged on SAP Integration Suite*

**Important exclusions from Upgrade Stability calculations:**
- SAP standard content for SAP Integration Suite (process integration) — managed by SAP, excluded
- SAP Datasphere and SAP Business Data Cloud standard content for SAP-to-SAP scenarios — managed by SAP, excluded

*Speaker note (slide 15): AIF should trigger the SAP Cloud ALM Monitor / Focus Run.*

---

## KPI 1: Upgrade Stability

### Context
<!-- source: slide 16 -->

**This KPI drives innovation adoption.**

- **Definition:** Measures the ratio of integration APIs that adhere to clean core principles — specifically, standard APIs released and supported on the [SAP Business Accelerator Hub](https://api.sap.com) *(slides 16, 21)* — versus those that do not, compared to the total amount of active interfaces.
- **Basis:** Uses SAP ISA-M and integration styles to **separate calculations for data and process integration**.
- **Scope:** Tracks use of SAP-managed content across SAP S/4HANA and standard assets from the [SAP Business Accelerator Hub](https://api.sap.com), such as integration flows for SAP Integration Suite.
- **Impact:** Drives the KPI for innovation adoption, as updates/new features released on cloud cycles are automatically incorporated by SAP.

**Benefits of tracking this KPI *(slide 16)*:**
- Clear visibility into all actively used interfaces (as-is analysis)
- Identification of interfaces that do not adhere to clean core principles or are inactive
- Actionable insights to guide transformation efforts towards a cleaner core
- Alignment with SAP's recommended best practices for stable, upgrade-ready integrations
- A quantifiable measure of progress when the KPI is calculated annually

**Calculation scope by integration type:**

<!-- source: slide 16 -->
| Scope | Rule |
|---|---|
| **Process integration — SAP-managed content** | SAP standard content for SAP Integration Suite is managed by SAP and must be **excluded** from calculation. This KPI is not relevant for SAP-managed integration content. |
| **Data integration — SAP to SAP** | SAP Datasphere and SAP Business Data Cloud standard content is managed by SAP and must be **excluded**; content relies on upgrade-stable and cloud-ready assets. |
| **Data integration — SAP to non-SAP ¹** | Must be evaluated based on defined metrics (standard, traditional, or customized data extractors). |
| **Process integration — custom ²** | Must be evaluated; interfaces without SAP standard content on SAP Integration Suite must be included. |

¹ *For SAP to non-SAP data integration scenarios and custom integration*  
² *Where no SAP standard integration content is leveraged on SAP Integration Suite*

---

### KPI 1: Calculation Details
<!-- source: slide 17 -->

**Formula:**

```
Usage of interface technology from type X* (in %) =

  # of activated interfaces from type X*
  ──────────────────────────────────────────────────────────────────
  Total # of activated interfaces (process and data calculated separately)

  * X = specific interface technology type:
      Process integration: OData, SOAP, IDoc, RFC, etc.
      Data integration:    ABAP Core Data Services, SAP BW Extractors, etc.
```

**Worked example *(slide 17)*:**
> SAP Readiness Check shows 38 active and used IDocs in the productive environment.  
> IDocs are classified as **traditional** interfaces.  
> Total number of all interfaces = 157.  
> → IDoc usage = 38 ÷ 157 = **24.2% traditional interfaces (IDocs)**

<!-- source: slide 17 -->
| Field | Value |
|---|---|
| **Recommended tools — Now** | SAP S/4HANA; SAP Readiness Check (limited functionality) |
| **Recommended tools — Future** | RISE with SAP Methodology Dashboard |
| **Prerequisites** | Run SAP Readiness Check on the productive environment and trace the data for several weeks |
| **Cadence** | Quarterly (during transformation journey); Twice a year (after reaching a stable state) |
| **Type** | Semi-automatic |

**Measurement guidance *(slide 17)*:** SAP Readiness Check — Integration Analysis. Deep dive into each available interface technology on SAP Readiness Check, identify the number of active interfaces per type, and determine the number of extensions.

**Key results *(slide 17)*:**
- Increase agility by minimizing integration complexity
- Accelerate adoption of innovations and new SAP features
- Reduce TCO and TDC
- Lower upgrade effort and risk through SAP-managed, upgrade-stable interfaces
- Ensure consistent security, compliance, and adherence to industry best practices

**Governance & Maturity relevance *(slide 17)*:**
- Maturity of Integration Landscape
- Maturity of SAP S/4HANA Readiness

---

## KPI 2: Operational Risk

### Context
<!-- source: slide 18 -->

Using central monitoring governance reduces operational risk. SAP provides robust expert tools to centralize and streamline business processes across SAP S/4HANA and SAP Integration Suite environments.

**Two complementary monitoring approaches:**

**1. SAP Application Interface Framework (AIF) monitoring in SAP S/4HANA:**
- SAP recommends AIF as the expert monitoring tool to oversee standard, traditional, and custom interface types within the SAP S/4HANA landscape
- Business users benefit from intuitive error analysis tools, enabling rapid access and resolution of issues

**2. End-to-end integration monitoring via SAP Cloud ALM:**
- For SAP Integration Suite, SAP recommends SAP Cloud ALM for monitoring integration
- The main focus is ensuring Integration & Exception Monitoring is activated in SAP Cloud ALM and alert notifications are properly set up
- Connecting surrounding systems (SAP S/4HANA and other LoB solutions) to SAP Cloud ALM enables centralized end-to-end monitoring

*AIF should trigger the SAP Cloud ALM Monitor / Focus Run *(slide 15 speaker notes)*.*

---

### KPI 2a: Expert Tool Monitoring Coverage
<!-- source: slide 19 -->

**Formula:**

```
% of monitored interfaces via expert tool =

  # of centrally monitored interfaces in SAP Application Interface Framework
  ──────────────────────────────────────────────────────────────────────────
  Total # of active and used interfaces identified by SAP Readiness Check
```

<!-- source: slide 19 -->
| Field | Value |
|---|---|
| **Recommended tools — Now** | SAP S/4HANA (productive environment) — SAP Application Interface Framework report, SAP Readiness Check |
| **Recommended tools — Future** | RISE with SAP Methodology Dashboard |
| **Prerequisites** | Currently requires semi-manual effort |
| **Cadence** | Twice per year (during transformation journey); Once a year (after reaching a stable state) |
| **Type** | Semi-automatic |

**Step-by-step measurement guidance *(slide 19)*:**
1. Use SAP Readiness Check to identify all activated interfaces
2. Go to transaction SA38 and run report `/AIF/IDX_TBL_OVERVIEW`
3. Count interfaces that do NOT have an entry in the table
4. Manual check: Go to customizing via transaction `/AIF/CUST` → check interface definition (namespace/name) in Define Interfaces. If found: it is configured for AIF monitoring.
5. Use transaction `/AIF/NOTIF_SETUP` to check whether an alert notification has been set up
6. Calculate the percentage of interfaces with active AIF monitoring

**Key results *(slide 19)*:**
- Streamlined error resolution
- Smarter workload and resource allocation
- Reduced operational risk via alert notifications
- Improved integration robustness through error analysis
- Enhanced system scalability and performance

**Governance & Maturity relevance *(slide 19)*:** Maturity of Operational Framework

---

### KPI 2b: End-to-End Integration Monitoring Using SAP Cloud ALM
<!-- source: slide 20 -->

**Score-based measurement — not a percentage:**

```
SAP Cloud ALM integration monitoring score:

  3 = End-to-end monitoring including SAP S/4HANA & LoB solutions is configured
  2 = Integration monitoring AND alert notification via SAP Cloud ALM are set up
  1 = Only integration monitoring is set up
  0 = Neither integration monitoring nor alert notification is set up for SAP Integration Suite
```

<!-- source: slide 20 -->
| Field | Value |
|---|---|
| **Recommended tools — Now** | SAP Integration Suite (productive environment), SAP Cloud ALM |
| **Recommended tools — Future** | RISE with SAP Methodology Dashboard |
| **Prerequisites** | SAP Cloud ALM must be connected to SAP Integration Suite; integration flows must fail to enable active monitoring (manual step) |
| **Cadence** | Twice per year (during transformation journey); Once a year (after reaching a stable state) |
| **Type** | Manual |

**Step-by-step measurement guidance *(slide 20)*:**
1. Within the Operations area of SAP Cloud ALM, set up Integration & Exception Monitoring for SAP Integration Suite and SAP S/4HANA (also for end-to-end monitoring)
2. In SAP Cloud ALM, verify whether integration flows are monitored (e.g., connection to message monitoring) and whether an alert notification has been configured

**Key results *(slide 20)*:**
- Minimize business disruptions by promptly addressing interface failures
- Enhance reliability and trust through robust end-to-end monitoring
- Detect and resolve integration issues quickly to mitigate negative business impact and operational risk
- Ensure efficient issue resolution with automatic alert notifications

**Governance & Maturity relevance *(slide 20)*:** Maturity of Operational Framework

---

## KPI 3: Innovation Adoption

### Context
<!-- source: slide 21 -->

Adopting modern integration technologies enables agility and drives innovation. This KPI assesses the extent to which modern SAP integration tools and technologies are being used within the organization's integration landscape — specifically, whether recommended SAP services have been activated and are in active use.

**Key focus areas *(slide 21)*:**
- **SAP Integration Suite usage:** Standard integration content from the [SAP Business Accelerator Hub](https://api.sap.com), reducing reliance on legacy or custom integrations
- **API-led strategy:** Leveraging API Management in SAP Integration Suite to establish an API-led strategy
- **B2B integration standardization:** Ensuring a high percentage of B2B integrations utilize Trading Partner Management (TPM) in SAP Integration Suite
- **Event-driven architecture:** Adopting SAP Integration Suite, Advanced Event Mesh (or SAP Event Mesh) for modern, scalable integration scenarios
- **Master data integration:** Using SAP Master Data Integration for consistent, centrally managed master data
- **Data integration:** Using SAP Datasphere and/or SAP Business Data Cloud for robust, secure, and scalable data integration

*This KPI focuses on the usage of SAP BTP integration solutions and modern technologies *(slide 21)*.*

---

### KPI 3: Adapting Modern Integration Technologies
<!-- source: slide 22 -->

**Formula:**

```
% of activated and used SAP integration technologies =

  # of actively used modern SAP integration technologies
  ──────────────────────────────────────────────────────
  Total # of modern SAP integration technologies (= 7)
```

**The 7 modern SAP integration technologies (denominator = 7) *(slide 22)*:**
1. SAP Integration Suite
2. SAP Integration Suite, API Management capability
3. SAP Integration Suite, Trading Partner Management capability
4. SAP Integration Suite, Advanced Event Mesh (or SAP Event Mesh)
5. SAP Master Data Integration
6. SAP Datasphere
7. SAP Business Data Cloud

<!-- source: slide 22 -->
| Field | Value |
|---|---|
| **Recommended tools — Now** | Different SAP tools using SAP Business Technology Platform |
| **Recommended tools — Future** | RISE with SAP Methodology Dashboard |
| **Prerequisites** | Requires purchase of SAP BTP services |
| **Cadence** | Once a year, and as part of evaluating new integration requirements |
| **Type** | Manual |

**Step-by-step measurement guidance *(slide 22)*:**
1. Log into SAP BTP Global and Sub accounts
2. Check activation status of each of the 7 tools listed above
3. Use Usage Analysis in SAP BTP to confirm active usage (not just activation)

**Key results *(slide 22)*:**
- Speed up innovation cycles by reducing reliance on legacy middleware
- Measure adoption and active usage of SAP's modern integration technologies
- Assess road map and features of available SAP integration solutions
- Explore SAP integration functionalities for business fit
- Prioritize transformation initiatives based on modernization needs

**Governance & Maturity relevance *(slide 22)*:** Maturity of Integration Landscape

---

## KPI 4: Agile Decision-Making and Operational Risks

### Context
<!-- source: slide 23 -->

The integrated toolchain enables transparency and agility. This KPI assesses whether the organization is leveraging the integrated toolchain to support agile and transparent decision-making for integration projects.

**Integrated toolchain lifecycle flow *(slide 23)*:**

<!-- source: slide 23 -->
| Step | Tool | Role in the lifecycle |
|---|---|---|
| 1 | SAP Signavio (BPM) | Business process requirements defined; integration requirements linked directly to business process models |
| 2 | SAP Cloud ALM (ALM) | Requirements defined, tracked, and managed throughout the project lifecycle |
| 3 | SAP LeanIX (EA management) | Integration architecture connected via the Interface Repository; clear visibility into the integration architecture |
| 4 | SAP Integration Suite — integration assessment (ISAM) | Integration assessments conducted; optimal integration approach formally identified using SAP Integration Solution Advisory Methodology |
| 5 | SAP Cloud ALM (project management) | Project delivery managed; integration developments tracked end-to-end |
| 6 | SAP LeanIX (interface repository) | Final integration documentation consolidated; comprehensive lifecycle visibility maintained |

*Note: This KPI is measured based on SAP products, but it also applies when using non-SAP products *(slide 23)*.*

---

### KPI 4: Capture Interface Documentation Lifecycle
<!-- source: slide 24 -->

**Formula:**

```
% of integration requirements covered per tool Y =

  # of maintained integration requirements in tool Y
  ────────────────────────────────────────────────────
  Total # of integration requirements in the organization's landscape

  Calculated separately for each of the 4 tools:
    Y₁ = SAP Signavio
    Y₂ = SAP LeanIX
    Y₃ = SAP Integration Suite (integration assessment / ISAM)
    Y₄ = SAP Cloud ALM
```

**What counts as "maintained" per tool *(slide 24)*:**

<!-- source: slide 24 -->
| Tool | What to count as maintained |
|---|---|
| **SAP Signavio** | Each integration requirement linked to a business process, captured in the BPM tool |
| **SAP LeanIX** | Detailed view of the integration requirement maintained in the EA management tool, resulting in an integration architecture |
| **SAP Integration Suite** | Tool-based assessment performed and documented consistently using SAP ISAM |
| **SAP Cloud ALM** | Status of the integration requirement implementation tracked in the project management tool |

<!-- source: slide 24 -->
| Field | Value |
|---|---|
| **Recommended tools — Now** | SAP Signavio, SAP LeanIX, SAP Integration Suite, SAP Cloud ALM |
| **Recommended tools — Future** | RISE with SAP Methodology Dashboard |
| **Prerequisites** | Currently a manual step |
| **Cadence** | Once a year, and as part of evaluating new integration requirements |
| **Type** | Manual |

**Measurement guidance *(slide 24)*:** Check within the integration requirement process whether your organization is leveraging the integrated toolchain — review each of the 4 tools.

**Key results *(slide 24)*:**
- Increase decision speed and accuracy: real-time visibility across business processes, integration architecture, and project progress enables stakeholders to respond quickly and confidently to change
- Break down silos: seamless data flow and transparency ensures business, IT, and project teams are aligned and working from the same up-to-date information
- Drive continuous improvement: insights from integrated tools reveal bottlenecks, integration gaps, and optimization opportunities
- Accelerate value realization: faster, better-informed decisions enable organizations to deliver innovation more rapidly and meet evolving business needs

**Governance & Maturity relevance *(slide 24)*:** Maturity of Integrated Toolchain

---

## KPI Measurement Summary

<!-- source: slides 17, 19, 20, 22, 24 -->
| KPI | Type | Cadence |
|---|---|---|
| Upgrade stability — process integration | Semi-automatic | Quarterly (transformation); Twice/year (stable) |
| Upgrade stability — data integration | Semi-automatic | Quarterly (transformation); Twice/year (stable) |
| Operational risk — AIF expert tool monitoring | Semi-automatic | Twice/year (transformation); Once/year (stable) |
| Operational risk — SAP Cloud ALM end-to-end | Manual | Twice/year (transformation); Once/year (stable) |
| Innovation adoption | Manual | Once/year |
| Agile decision-making / toolchain lifecycle | Manual | Once/year |

---

## Suggested FAQ / Test Cases
<!-- Use these to validate the skill after publishing this file -->

| # | Question | Expected answer summary | Source location |
|---|---|---|---|
| 1 | What are the four KPI categories for Clean Core integration? | Upgrade stability, Operational risk, Innovation adoption, Agile decision-making and operational risks | slide 13 |
| 2 | How is the Upgrade Stability KPI calculated? | Ratio of activated interfaces from technology type X divided by total activated interfaces. Process and data integration calculated separately. SAP-managed content excluded. | slide 17 |
| 3 | What is the denominator in the Innovation Adoption KPI? | 7 — the total number of modern SAP integration technologies assessed | slide 22 |
| 4 | Which 7 technologies are assessed for the Innovation Adoption KPI? | SAP Integration Suite, API Management capability, Trading Partner Management capability, Advanced Event Mesh (or SAP Event Mesh), SAP Master Data Integration, SAP Datasphere, SAP Business Data Cloud | slide 22 |
| 5 | How is the SAP Cloud ALM monitoring KPI scored? | Score of 0–3: 0=no monitoring, 1=integration monitoring only, 2=monitoring + alert notification, 3=full end-to-end including S/4HANA & LoB | slide 20 |
| 6 | What is the cadence for the Upgrade Stability KPI? | Quarterly during transformation; twice a year after reaching a stable state | slide 17 |
| 7 | What transaction do I use to check AIF monitoring configuration? | SA38 → report /AIF/IDX_TBL_OVERVIEW to identify interfaces; /AIF/CUST for customizing; /AIF/NOTIF_SETUP for alert notifications | slide 19 |
| 8 | Is SAP standard content for SAP Integration Suite included in the Upgrade Stability calculation? | No — SAP-managed standard content for SAP Integration Suite is explicitly excluded from the calculation | slide 16 |
| 9 | What is the formula for the Agile Decision-Making KPI? | # of maintained integration requirements in tool Y divided by total # of integration requirements — calculated separately for SAP Signavio, SAP LeanIX, SAP Integration Suite (ISAM), and SAP Cloud ALM | slide 24 |
| 10 | What are the 4 value driver categories in the Clean Core measurement framework? | Strategy enablement, risk mitigation, business value, IT spend effectiveness (TCO) | slide 8 |
| 11 | Is the data integration KPI separate from the process integration KPI for Upgrade Stability? | Yes — the KPI overview table (slide 15) shows two separate KPIs under Upgrade Stability: one for process integration and one for data integration | slide 15 |
| 12 | What tools make up the integrated toolchain for the Agile Decision-Making KPI? | SAP Signavio (BPM), SAP LeanIX (EA management), SAP Integration Suite integration assessment (ISAM), SAP Cloud ALM (ALM + project management) | slides 23–24 |

---

## Glossary Contributions
<!-- Add these to the central clean-core-glossary.md if not already present -->

| Term | Definition | Source |
|---|---|---|
| KPI (Key Performance Indicator) | A specific type of metric directly linked to strategic objectives, used to evaluate performance against defined goals | KPI Deck SAP1222195, slide 10 |
| Metric | A quantifiable measure used to track and assess the status of a specific process or activity; not always tied to strategic goals | KPI Deck SAP1222195, slide 10 |
| Value driver | An activity or capability that contributes measurable value across business value, IT spend effectiveness (TCO), risk mitigation, or strategy enablement categories | KPI Deck SAP1222195, slide 10 |
| Upgrade stability | KPI category measuring the ratio of interface technologies adhering to clean core principles vs. total active interfaces — calculated separately for process and data integration | KPI Deck SAP1222195, slide 13 |
| TDC (Total Development Cost) | Development cost metric used alongside TCO in integration complexity assessment | KPI Deck SAP1222195, slide 17 |
| AIF (SAP Application Interface Framework) | SAP expert monitoring tool for overseeing interface types (standard, traditional, and custom) within SAP S/4HANA | KPI Deck SAP1222195, slides 18–19 |
| Trading Partner Management (TPM) | SAP Integration Suite capability for standardizing and managing B2B communications with external trading partners | KPI Deck SAP1222195, slide 21 |
| SAP ISA-M / ISAM | SAP Integration Solution Advisory Methodology — structured approach for defining integration strategy and assessing technology fit | KPI Deck SAP1222195, slides 17, 23 |
| SAP Business Accelerator Hub | SAP's publicly available hub for standard integration content, APIs, and business accelerators — [api.sap.com](https://api.sap.com) | KPI Deck SAP1222195, slides 16, 21 |

---

---

## ⚠️ Publishing Checklist

Before committing this file to the skill repository:

### Content review
- [ ] Read the full generated MD and verify accuracy of all extracted text
- [ ] **Resolve ambiguity:** Confirm Q/NQ classification for "Reduce cybersecurity risks" and "Reduce operational risks" in the benefits table — Q/NQ markers are not visible in extracted text from slide 12 (may be color-coded in the visual)
- [ ] Verify the worked example on slide 17: the existing file stated 38 IDocs / 157 total = 24.2%; the new source says "38 active and used IDocs" with "Total number of all interfaces = 157" — confirm these figures are correct in the published v1.3

### Cross-references (gate — do not publish with unresolved references)
- [ ] Confirm `./05-governance-maturity-integration.md` is the correct file for the Governance & Maturity deck reference
- [ ] Decide on Clean Core L2 Deck: create `00-l2-deck-clean-core.md` or accept [PENDING] status
- [ ] Verify SAP Business Accelerator Hub URL: https://api.sap.com is the correct public URL

### Images
- [ ] Extract 2 images from slide 9 to `assets/kpi-integration/`:
  - `kpi-slide09-rise-dashboard-overview.png`
  - `kpi-slide09-rise-dashboard-system-view.png`
  - Run `extract_assets.py` from the directory containing the PPTX
- [ ] Write 3–5 sentence description for each of the 2 image placeholders

### Sensitivity
- [ ] No blocking sensitivity issues found — ✅ clean
- [ ] Slide 6 roadmap language confirmed acceptable (publicly published document, standard SAP hedging)

### Repo housekeeping
- [ ] File path: `knowledge/04-kpi-integration.md` *(replaces previous version sourced from SAP1240359)*
- [ ] Save raw source file to `sources/` (gitignored — do not commit)
- [ ] Update `SKILL.md` knowledge table entry for `04-kpi-integration.md` to reflect new source (SAP1222195)
- [ ] Create `assets/kpi-integration/` directory before running extraction script
- [ ] Run `python3 scripts/zip-skills.py` to regenerate the skill zip
- [ ] Change `md_status: draft` → `md_status: published`
- [ ] Commit: `git add knowledge/04-kpi-integration.md && git commit -m "update 04-kpi-integration: rebase on dedicated integration KPI deck SAP1222195 v1.3"`

### Optional passes
- [ ] FAQ test cases extracted (12 pairs above) — run against deployed skill to validate
- [ ] Glossary terms (9 entries above) — add to central `clean-core-glossary.md`
