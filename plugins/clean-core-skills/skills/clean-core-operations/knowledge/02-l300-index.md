# L300 Operations Deck — Master Index

**Deck:** Clean Core Operations – L300 | SAP1268919 | Published November 2025
**External link:** https://dam.sap.com/mac/u/a/qD4wK6P?rc=10&doi=SAP1268919
**Operations whitepaper:** https://dam.sap.com/mac/app/p/pdf/asset/preview/5AeMUTu?ltr=a&rc=10&doi=SAP1327956

The L300 deck is split into five section files and one reference appendix. Use this index to navigate to the right file for any topic, and to understand what each file contains.

---

## File Map

| File | Deck sections | Slides covered | What it contains |
|---|---|---|---|
| `02-l300-s1-why-and-what.md` | Sections 1, 2, 3 | 2, 4–9, 11–12, 15–20, 20–23 | Why operations matters; what clean core operations is; the five principles and their guidelines; the four dimensions of operations; why operations is cross-principle |
| `02-l300-s2-governance.md` | Section 4a | 21–22, 35–36, 38–45 | Eight governance and operational practices in detail: RISE with SAP Methodology, cCOE, SSB, SAP Activate, OCM, OCC, ALM/DevOps, release management; four performance area summaries |
| `02-l300-s3-toolchain.md` | Section 4b | 23–27, 47–49 | Integrated toolchain rationale and components; toolchain by lifecycle phase; software stack currency; SAP Solution Manager/Focused Run transition; integrating non-SAP tools |
| `02-l300-s4-software-stack.md` | Section 4d | 51–54 | Staying current on SPS/FPS; aligning innovations with release planning; test automation for updates; leveraging the full integrated toolchain for innovation adoption |
| `02-l300-s5-performance.md` | Sections 4c, 4e, 4f | 29–33, 56–60, 62–64, 66–70, 72–74, 76–77 | Operational efficiency; secure operations (security baseline, Secure Operations Map); agile delivery and DevOps; managing and reducing technical debt |
| `02-l300-reference.md` | Reference Appendix | — | Web-researched topic summaries for all key tools and frameworks referenced in the deck (17 entries, extraction date 2026-10-22) |

---

## Section Summaries

### S1: Why and What (why-and-what.md)

Operations is the fifth and cross-cutting clean-core principle. This section makes the foundational case:

- **Why operations matters** — SAP S/4HANA cloud transformations require a new operating model. IT's role shifts from "keeping the lights on" to agile innovation delivery at scale. Operations thinking must start before go-live and embed across all other principles.
- **What clean core operations is** — a cross-principle approach integrating governance, people, and practices with an integrated toolchain. Four outcomes: drive agility, ensure governance, improve efficiency, strengthen reliability.
- **Key guidelines** — four guidelines that cut across all sections: (1) leverage SAP innovations; (2) embed governance and agile practices; (3) embed proactive agile methods; (4) enable the integrated toolchain.
- **Per-principle clean-core guidelines** — a table covering what "clean core" means specifically for Processes, Extensibility, Data, Integration, and Operations.
- **Four dimensions of operations** — Governance, Software Stack, Operational Practices (OPS-01 to OPS-08), and End-to-end Toolchain. These are the building blocks everything else in the deck maps to.

**Use this file for:** Questions about why operations matters, the five-principle model, cross-principle definitions, what the four dimensions are, the per-principle guidelines summary.

---

### S2: Governance and Operational Practices (governance.md)

This is the most governance-dense section, covering the eight named practices in detail. Each practice entry includes: what it is, key topics, when to consider it by SAP Activate phase, and toolchain relevance.

**The eight practices:**
1. **Apply the RISE with SAP Methodology** — standardised framework; clean core quality gates; RISE with SAP Methodology Dashboard; customer engagement model.
2. **Set up a Customer Centre of Expertise (cCOE)** — joined business/IT hub; core functions (strategy, governance, information, contract, architecture, supportability); effectiveness vs efficiency; accreditation.
3. **Establish a Solution Standardisation Board (SSB)** — governance body for fit-to-standard; evaluates and approves/rejects design deviations; operates throughout lifecycle; critical in Explore and Realize.
4. **Use SAP Activate for agile project delivery** — six phases; fit-to-standard workshops; backlog; configuration and extension; testing; cutover.
5. **Empower users via Organisational Change Management (OCM)** — six dimensions; must start pre-project; runs through hypercare.
6. **Run an Operations Control Center (OCC)** — monitoring, alerting, dashboarding; critical incident management; change transparency; continuous improvement; governed by SAP Cloud ALM / SAP Focused Run.
7. **Embrace agile ALM and DevOps** — sprint-based agile with SAP Activate; CI and automated testing; DevOps Three Ways.
8. **Implement a robust release management strategy** — release types; long/short-term cycles; software change management; fully supported by SAP Cloud ALM.

Also contains the cross-principle enabler and performance area summary tables (Slides 35–36), a useful one-page cheat sheet for all of Section 4.

**Use this file for:** Questions about any of the eight governance/operational practices; cCOE structure; SSB mechanics; OCM dimensions; OCC design; SAP Activate phases; release management; DevOps Three Ways.

---

### S3: Enable the Integrated Toolchain (toolchain.md)

Covers the integrated toolchain as a capability, its components, and deployment guidance.

**Core content:**
- **Why the toolchain matters** — consistent artefact reuse, alignment of strategy/architecture/process/solution, reliable operations, higher adoption, continuous innovation without breaking the core.
- **Six core toolchain components** — SAP Signavio, SAP LeanIX, SAP Cloud ALM, SAP Build, WalkMe, SAP Business Transformation Center.
- **Extended toolchain** — adds digital discovery assessment, RISE with SAP System Transition Workbench, Tricentis solutions, Joule/SAP Business AI, SAP Solution Extensions partners.
- **Toolchain by lifecycle phase** — Discover/Onboard, Modernise/Run, Continuously Innovate; which tools apply at which stage.
- **Software stack currency** — innovation readiness, operational risk reduction, cybersecurity risk reduction. Why staying on recent FPS/SPS matters.
- **Deployment guidance** — plan and begin adoption early; define governance model; define KPIs for tool adoption; phase-by-phase adoption.
- **SAP Solution Manager / SAP Focused Run** — maintenance timeline (Solution Manager mainstream ends 2027); when Focused Run is appropriate vs SAP Cloud ALM.
- **Non-SAP tool integration** — integration options for SAP Cloud ALM, Signavio, LeanIX, and Tricentis with non-SAP tools.

**Use this file for:** Questions about which tools are in the toolchain; what SAP Cloud ALM does vs LeanIX vs Signavio; what happens to SAP Solution Manager; how to integrate non-SAP tools; how the toolchain maps to lifecycle phases.

---

### S4: Adopt Latest SAP Business Suite Innovations (software-stack.md)

Focused specifically on the software stack innovation adoption dimension — keeping S/4HANA current and using that currency to drive business value.

**Core content:**
- **Adopt the latest SPS/FPS versions** — SAP Readiness Check; clean core KPIs for security compliance (Age of SPS) and innovation readiness (Age of Release, Age of FPS); measurement via SAP Cloud ALM, SAP EarlyWatch Alert, SAP for Me.
- **Align innovations with release planning** — SAP Road Map Explorer; release calendar alignment; types of releases (major vs minor); requirements review cadence.
- **Ensure test automation to minimise risk during updates** — workload reduction; consistency and accuracy; regression testing; automated validation post-upgrade; Tricentis.
- **Leverage the integrated toolchain for innovation adoption** — tool roles for People (WalkMe, SAP Enable Now), Processes (Signavio), Applications (LeanIX, Cloud ALM, BTP, Tricentis), Data (BTC, Syniti, SAP ILM, OpenText).

**Use this file for:** Questions about FPS/SPS currency; what the clean-core KPIs measure for operations; how the Road Map Explorer is used; why test automation is critical for innovation adoption; what tools support each adoption dimension.

---

### S5: Performance of Effective IT Operations (performance.md)

The most extensive section file, covering the four "performance" areas that are specific to Operations as a principle (rather than cross-cutting enablers):

**Operational efficiency (Slides 29–30, 56–60):**
- Landscape and resource management using SAP Cloud ALM, LeanIX, and Signavio.
- RISE with SAP Methodology collaboration model — enterprise architects, onboarding advisors, transformation preparation service, qualified partners.
- Defining clear roles and responsibilities across customer, SI, AMS, and SAP.
- Monitoring, alerting, and event management — SAP Cloud ALM, SAP Focused Run, SAP Solution Manager (with transition timeline).
- Aligning processes with business needs across the full SAP Business Suite.

**Secure operations (Slides 31, 62–64):**
- SAP security baseline — definition, structure, SAP Security Baseline Template.
- SAP Secure Operations Map — five dimensions, 16 topics.
- Going beyond the baseline — deviation documentation, rationale, owners.

**Agile delivery and DevOps (Slides 32, 66–70):**
- Streamlining processes and tools using RISE with SAP Methodology post-go-live.
- Boosting speed, quality, and consistency — SAP Activate + BTP + Tricentis + SAP Cloud ALM.
- Test orchestration, manual and automated execution, impact analysis, CI/CD quality gates.
- Accelerating release cycles with SAP Cloud ALM (release management, change and deployment management, requirements and test management).
- Optimising IT operations as a business-aligned service (cCOE, business transformation model).

**Track and reduce technical debt (Slides 33, 72–74):**
- Regularly reviewing non-compliant requirements — requirement-driven implementation, modern extensibility, governance via SAP Cloud ALM.
- Measuring and improving with the SAP product road map — strategic KPI alignment, process performance, AI/automation planning, release and upgrade planning, collaboration.
- Using the SSB for ongoing technical debt governance in the Run phase.

**Use this file for:** Questions about operational efficiency in Run; how to structure monitoring; what SAP Focused Run vs Cloud ALM is best for; security baseline and Secure Operations Map details; agile delivery practices; release cycle mechanics; managing technical debt post go-live; SSB in Run.

---

### Reference Appendix (reference.md)

Contains web-researched factual summaries (extraction date 2026-10-22) for 17 tools and frameworks:

| Entry | What it covers |
|---|---|
| RISE with SAP Methodology | Three pillars; RISE with SAP Methodology Dashboard; clean-core success plan; Joule/AI integration |
| SAP Activate Methodology | Six phases; OCM as cross-topic; Road Map Viewer; Solution Adoption workstream |
| Customer Centre of Expertise (cCOE) | Five core functions; three-tier model; accreditation; cCOE best practices |
| Solution Standardisation Board (SSB) | Governance model; KDDs; 5 Golden Rules; maturity assessment; post-go-live role |
| SAP Organisational Change Management (OCM) | Six dimensions; SAP Activate alignment; Cloud ALM OCM Road Map (August 2025) |
| Operations Control Center (OCC) | OCC model; responsibilities; SAP Cloud ALM / Focused Run capabilities; OCC Dashboard |
| SAP Cloud ALM | Implementation, Operations, Service; monitoring capabilities; Autonomous ALM strategy; cost |
| SAP LeanIX | EAM platform; AI-assisted inventory builder; integration with Signavio and Integration Suite |
| SAP Signavio | Process Intelligence, Insights, Manager; AI features (text-to-widget, AI Process Modeler); Gartner MQ |
| Tricentis | Enterprise Continuous Testing; model-based automation; LiveCompare; SAP Cloud ALM integration; cloud-native rebuild |
| SAP Focused Run | OCC Dashboard; hybrid monitoring; EOL context relative to Solution Manager |
| SAP Security Baseline and Secure Operations Map | Five layers; 16 topics; baseline template; Configuration & Security Analysis tooling |
| SAP Road Map Explorer | How to use it; notification support; SAP Business AI road map view; integration with SAP for Me |
| SAP Enable Now / WalkMe transition | Transition timeline; Enable Now EOL; WalkMe GA date; what changes |
| SAP Application Interface Framework (AIF) | What it monitors; key transactions; Cloud ALM integration; S/4HANA Cloud surfaces |
| SAP Business AI and Joule | Four interaction modes; collaborative AI agents; Joule Studio; 400+ use cases; language support |
| SAP BTP | Five pillars; extensibility model; 2025 agentic capabilities (A2A, MCP) |
| SAP Integration Suite | Cloud Integration, API Management, Event Mesh, B2B, Open Connectors; AI-assisted dev 2025 |
| SAP S/4HANA Release Management | Two-year major cycle; FPS cadence; S/4HANA 2025 release; clean-core KPIs; Readiness Check |
| SAP Technical Debt / Custom Code | Four-level extensibility maturity; remediation sequence; Custom Code Assistant (Joule-powered) |
| SAP DevOps / CI/CD | SAP Cloud Transport Management; SAP CI/CD Service; ALM integration; Three Ways; Tricentis pipeline role |

**Use this file for:** Background context on any specific tool or framework; factual detail about product features, timelines, and SAP strategic direction that goes beyond what is summarised in the slide-content files.

---

## Quick Topic Lookup

| Topic / Question | Go to |
|---|---|
| Why does operations matter? | s1, Slides 4–9 |
| What is clean core operations? | s1, Slides 11–12 |
| The five clean-core principles | s1, Slides 17–20 |
| Operations is cross-principle | s1, Slides 17–23 |
| Four dimensions of operations | s1, Slides 19–20 |
| Per-principle clean-core guidelines | s1, Slide 16 |
| RISE with SAP Methodology (overview) | s2, Slide 38 |
| RISE with SAP Methodology (deep background) | reference.md |
| cCOE — structure and purpose | s2, Slide 39 |
| cCOE — accreditation and deep background | reference.md |
| Solution Standardisation Board (SSB) | s2, Slide 40 |
| SSB in Run phase / technical debt | s5, Slide 74 |
| SAP Activate phases | s2, Slide 41 |
| OCM dimensions and approach | s2, Slide 42 |
| Operations Control Center (OCC) | s2, Slide 43 |
| ALM and DevOps practice | s2, Slide 44 |
| Release management practice | s2, Slide 45 |
| Cross-principle enabler + performance area summary | s2, Slides 35–36 |
| Integrated toolchain components | s3, Slides 23–26 |
| Toolchain by lifecycle phase | s3, Slide 24 |
| SAP Solution Manager / Focused Run transition timeline | s3, Slide 48 |
| Integrating non-SAP tools | s3, Slide 49 |
| Software stack currency (SPS/FPS) | s4, Slide 51 |
| SAP Road Map Explorer (operational use) | s4, Slide 52 |
| Test automation for updates | s4, Slide 53 |
| Toolchain roles for innovation adoption | s4, Slide 54 |
| Operational efficiency — monitoring and alerting | s5, Slide 59 |
| Roles and responsibilities across SAP/partner/customer | s5, Slide 58 |
| Security baseline | s5, Slide 62 |
| SAP Secure Operations Map | s5, Slide 63 |
| Going beyond the baseline | s5, Slide 64 |
| Agile delivery — streamlining processes | s5, Slide 66 |
| Agile delivery — test strategies | s5, Slide 68 |
| Agile delivery — release cycles in SAP Cloud ALM | s5, Slide 69 |
| IT as a business-aligned service | s5, Slide 70 |
| Technical debt — non-compliant requirements | s5, Slide 72 |
| Technical debt — SAP product road map | s5, Slide 73 |
| SAP Cloud ALM — deep background | reference.md |
| SAP LeanIX — deep background | reference.md |
| SAP Signavio — deep background | reference.md |
| Tricentis — deep background | reference.md |
| SAP Focused Run vs Cloud ALM | reference.md |
| Security Baseline + Secure Operations Map (deep) | reference.md |
| SAP BTP extensibility model | reference.md |
| Custom code remediation (four-level model) | reference.md |
| DevOps / CI/CD technical detail | reference.md |
