# L300 Operations Deck — Reference Appendix: Topic Summaries

**Source deck:** Clean Core Operations – L300 | SAP1268919 | Published November 2025
**Purpose:** Web-researched summaries of every key topic, tool, and framework referenced in the L300 deck. Each entry notes its extraction date so consumers can judge currency. Use this file when a query requires deeper background on a specific tool or concept rather than deck slide content.

> **Extraction date for all entries:** 2026-10-22

**Key document links:**
- L300 deck (external): https://dam.sap.com/mac/u/a/qD4wK6P?rc=10&doi=SAP1268919
- Operations whitepaper (most authoritative): https://dam.sap.com/mac/app/p/pdf/asset/preview/5AeMUTu?ltr=a&rc=10&doi=SAP1327956

---

## RISE with SAP Methodology

**Source:** https://www.sap.com/products/erp/rise/methodology.html | https://assets.dm.ux.sap.com/sap-user-groups/pdfs/250917_rise_with_sap_methodology_2.pdf

RISE with SAP Methodology is SAP's comprehensive transformation framework for moving to cloud ERP. It rests on three pillars: a **standardised framework** (scalable project road maps with clean-core quality gates built on SAP Activate), an **integrated toolchain** (SAP Cloud ALM, SAP Signavio, SAP LeanIX, and SAP Build), and **expert guidance** (onboarding advisors, enterprise architects, and qualified partners end-to-end). The methodology explicitly extends beyond go-live into ongoing Run operations, with guidance for housekeeping, monitoring, release management, and continuous optimisation. A central **RISE with SAP Methodology Dashboard** gives lead architects a real-time view of system status, clean-core ratings, and peer group benchmarks. The framework incorporates the **clean core success plan** — a set of quality checkpoints across all five clean-core dimensions — and is available directly within SAP Cloud ALM as a guided onboarding experience. Joule AI integration across all RISE components became a 2025/2026 emphasis, with 400+ AI use cases embedded across the portfolio.

---

## SAP Activate Methodology

**Source:** https://www.sap.com/canada/products/erp/activate-methodology.html | https://learning.sap.com/courses/discovering-sap-activate-implementation-tools-and-methodology

SAP Activate is SAP's **innovation adoption framework** for SAP S/4HANA and cloud implementations. It structures projects into **six phases**: Discover (define business case and scope), Prepare (plan, onboard, provision), Explore (fit-to-standard workshops, backlog), Realize (configure, build, test in agile iterations), Deploy (cutover, go-live, hypercare), and Run (operate, monitor, optimise). The methodology is built on SAP Best Practices and guided configuration, and incorporates **Organisational Change Management (OCM)** as a dedicated cross-topic workstream. SAP Activate content is delivered via the **Road Map Viewer** and is consumed within SAP Cloud ALM as structured task templates. The **Solution Adoption workstream** covers Value Management, OCM, and user training. SAP Activate is fully aligned to the RISE with SAP Methodology, meaning clean-core activities, quality gates, and toolchain adoption are embedded in every phase.

---

## Customer Centre of Expertise (cCOE)

**Source:** https://support.sap.com/en/offerings-programs/ccoe.html | https://www.sapusers.org/static/7af8f6e0-da59-44b8-87d3bf43dfc080a6/SAPCOEInsightsPaper.pdf

The SAP **Customer Centre of Expertise (cCOE)** is the customer-side expert team that bridges business and IT for all SAP-related activities. It bundles SAP know-how across business units to align business priorities with IT, deliver innovative solutions, and guarantee business continuity. SAP defines **five core functions**: Strategy, Governance & Organisation; Information and Knowledge Management; Contract and License Management; Continuous Success (innovation and change coordination); and Supportability and Collaboration (support desk and remote service). The cCOE framework also addresses three-tier areas: Core Functions, Value Stream Functions, and Business Applications Functions. SAP offers formal **team accreditation** on a two-year cycle, where an SAP auditor evaluates maturity against best practices. Accredited cCOEs can access additional SAP benefits and collaboration opportunities. The cCOE should be established early and maintained throughout transformation and run phases.

---

## Solution Standardisation Board (SSB)

**Source:** https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-sap/two-key-types-of-governance-bodies-for-your-sap-s-4hana-cloud-project/ba-p/13573874 | https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-sap/practical-governance-to-drive-fit-to-standard-mindset-in-your-sap-s-4hana/ba-p/13429974

The **Solution Standardisation Board (SSB)** is the governance body embedded in SAP Activate to enforce fit-to-standard decisions and protect clean-core compliance. It reviews deviations from SAP standard processes, approves only justified exceptions, and requires documented decision records (KDDs). The SSB assesses risks, value cases, and cross-team impact for every design gap. It operates throughout the project lifecycle — heavier during Explore and Realize phases, then continues in Run to manage ongoing technical debt. In the RISE with SAP Methodology, an **SSB governance maturity assessment questionnaire** is used to evaluate current governance practices and drive improvement through targeted sessions and workshops. The SSB also governs extensibility decisions — controlling what custom code or extensions may be introduced — and aligns directly with the **5 Golden Rules** of clean core. Post go-live, the SSB reviews existing technical debt against new standard capabilities as they become available.

---

## SAP Organisational Change Management (OCM)

**Source:** https://learning.sap.com/courses/discover-organizational-change-management-in-sap-cloud-projects | https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-sap/introducing-the-organizational-change-management-cross-topic-in-the-sap/ba-p/13749103

SAP's **Organisational Change Management (OCM)** is its structured approach to managing the people side of cloud ERP transformations. It is fully aligned to SAP Activate phases: Discover (scope OCM, build team), Prepare (stakeholder mapping, high-level impact), Explore (impact analysis, risk tracking), Realize (detailed impact by user group, training content development), Deploy (business readiness assessment, user training delivery), Run (ongoing adoption, communication of new releases). OCM is organised into **six dimensions**: Change Strategy, Change Leadership, Change Communication, Change Realization, Change Enablement, and Change Effectiveness. As of August 2025, SAP published a dedicated **OCM Road Map** inside SAP Cloud ALM providing structured, modular OCM tasks, deliverables, and accelerators aligned with SAP Activate. OCM should begin before project kickoff (sponsorship, vision) and run through hypercare and sustained adoption reinforcement in Run.

---

## Operations Control Center (OCC)

**Source:** https://community.sap.com/t5/technology-blog-posts-by-sap/sap-intelligent-operations-control-center-topics-and-examples-part-i/ba-p/13504283 | https://support.sap.com/en/alm/sap-focused-run/expert-portal/occ-dashboard.html

The **SAP Operations Control Center (OCC)** is an operational model and, optionally, a physical entity in the IT organisation that provides centralised transparency across the hybrid SAP landscape. Its core responsibilities are monitoring, alerting, reporting and analytics, dashboarding, root-cause analysis, and orchestrated continuous improvement. The OCC sits above typical IT support layers and covers both technical and business-process dimensions. SAP describes it as part of the cCOE best-practice model. Classic OCC was implemented using SAP Solution Manager and SAP Focused Run, while SAP Cloud ALM is the cloud-native successor. **SAP Cloud ALM for Operations** provides the OCC-equivalent capabilities: Business Process Monitoring, Integration & Exception Monitoring, Job & Automation Monitoring, Real User & Synthetic User Monitoring, Health Monitoring, and Configuration & Security Analysis. SAP Focused Run remains relevant for large, complex, or on-premise-heavy landscapes and can be integrated directly with SAP Cloud ALM for hybrid operation.

---

## SAP Cloud ALM

**Source:** https://support.sap.com/en/alm/sap-cloud-alm.html | https://support.sap.com/en/alm/sap-cloud-alm/operations.html

**SAP Cloud ALM** is SAP's cloud-based Application Lifecycle Management solution for cloud and hybrid SAP customers. It covers the full lifecycle across three areas: **Implementation** (project setup and management, SAP Activate road map templates, fit-to-standard workshops, process documentation, test management, deployment), **Operations** (end-to-end monitoring and alerting across processes, integrations, users, jobs, applications, and cloud services), and **Service** (collaboration and transparency across the SAP support and service delivery process). Operations monitoring capabilities include Business Process Monitoring with anomaly detection, Integration & Exception Monitoring, Job & Automation Monitoring, Health Monitoring, User & Performance Monitoring (real-user and synthetic), and embedded analytics for root-cause analysis. As of 2025, SAP has also published a strategy for **Autonomous ALM** — using AI agents (including Joule) to progressively automate issue identification, remediation, and operational decisions. SAP Cloud ALM is provided free of charge to RISE with SAP and cloud customers.

---

## SAP LeanIX

**Source:** https://www.sap.com/products/business-transformation-management/leanix-solutions.html | https://news.sap.com/uk/2024/06/sap-accelerates-business-transformations-with-the-combined-power-of-sap-leanix-sap-signavio-and-rise/

**SAP LeanIX** is SAP's Enterprise Architecture Management (EAM) platform, acquired in 2023 and now part of SAP's Business Transformation Management portfolio. Its primary role in SAP transformations is to provide **architectural transparency**: mapping applications, interfaces, user groups, lifecycle states, dependencies, and business capabilities across the IT landscape. LeanIX is used to: assess the current as-is architecture; identify dependencies and risks in complex ERP environments before S/4HANA migration; design target-state architectures with roadmaps, initiatives, and milestones; and monitor the application landscape continuously for improvement potential. It integrates natively with **SAP Signavio** to link business process context to application and lifecycle data. In 2025, SAP added an **AI-assisted inventory builder** allowing architects to extract architectural elements from documents, PDFs, and images automatically. LeanIX also integrates with SAP Integration Suite via prebuilt adapters for non-SAP product landscapes.

---

## SAP Signavio

**Source:** https://www.sap.com/products/business-transformation-management/process-mining.html | https://community.sap.com/t5/technology-blog-posts-by-sap/sap-signavio-july-2025-release-sap-signavio-process-insights-and/ba-p/14148361

**SAP Signavio** is the process intelligence and business process transformation suite within SAP's Business Transformation Management portfolio. It covers three integrated products: **Process Intelligence** (process mining — data-driven analysis of how processes actually run, identifying bottlenecks and improvement opportunities), **Process Insights** (value discovery and improvement prioritisation), and **Process Manager** (process modelling, documentation, collaboration, and governance). Signavio connects to SAP and non-SAP systems to extract event logs and visualise end-to-end process performance. In 2025, SAP introduced **AI-assisted analysis** features including text-to-widget (generate analytics dashboards from natural language) and text-to-insight (conversational process analysis), and added root-cause analysis on event graphs. An **AI Process Modeler** was launched in March 2025 with text-to-process capability. Signavio was named a **Gartner Magic Quadrant Leader for Process Mining Platforms** for the third consecutive year in 2025. In the clean-core toolchain, Signavio is the primary tool for process governance, fit-to-standard design, and continuous process improvement monitoring.

---

## Tricentis (SAP Enterprise Continuous Testing)

**Source:** https://www.tricentis.com/sap | https://support.sap.com/en/alm/partners/test-automation.html | https://www.tricentis.com/news/tricentis-expands-capability-integrated-toolchain-rise-sap

**Tricentis** is SAP's strategic partner and the recommended test automation platform for SAP. Its core offering for SAP landscapes is **SAP Enterprise Continuous Testing by Tricentis**, which combines model-based, codeless, and AI-assisted test automation. Key capabilities: model-based test automation that creates reusable modules executable across any SAP release; AI-assisted test creation from plain-text business process descriptions; end-to-end process coverage across SAP and non-SAP systems (SAP GUI, Fiori, APIs, cloud services); **LiveCompare** for change impact analysis (risk-based testing to identify what changed and what needs retesting); and integration with external DevOps tools (Jenkins, Azure DevOps). Tricentis integrates with **SAP Cloud ALM** for test design, orchestration, execution monitoring, and reporting. In May 2025, Tricentis announced a rebuilt cloud-native version with zero-footprint execution, directly injected into the SAP RISE integrated toolchain. It is available to SAP customers under SAP Enterprise Support. Test automation via Tricentis is the primary means by which organisations can safely adopt frequent SAP updates and Feature Pack Stacks without extensive manual regression testing.

---

## SAP Focused Run

**Source:** https://support.sap.com/en/alm/sap-focused-run.html | https://support.sap.com/en/alm/sap-cloud-alm/transition-to-sap-cloud-alm.html

**SAP Focused Run** is an on-premise, operations-focused ALM platform designed for service providers and customers with extensive or complex hybrid landscapes. It provides advanced monitoring use cases including Application & System Monitoring, Integration & User Monitoring, Job & Automation Monitoring, Maintenance Certificate Management, Configuration & Security Analysis, and an **OCC Dashboard** for building custom views of key operational metrics. Focused Run can be integrated directly alongside SAP Cloud ALM — SAP's recommendation is to use Cloud ALM as the primary platform and add Focused Run where extensive on-premise or high-volume monitoring needs exceed Cloud ALM's scope. **EOL context**: SAP Solution Manager 7.2 mainstream maintenance ends **31 December 2027**, with extended maintenance (customer-specific, additional cost) possible until **2030**. SAP recommends completing the transition to SAP Cloud ALM before 2027. SAP Focused Run has **independent mainstream maintenance beyond 2027** (confirmed beyond 2030 per SAP's published strategy) and is not subject to the same timeline as Solution Manager.

---

## SAP Security Baseline and SAP Secure Operations Map

**Source:** https://community.sap.com/t5/technology-blog-posts-by-sap/a-holistic-approach-to-sap-security-introducing-the-secure-operations-map/ba-p/14084296 | https://userapps.support.sap.com/sap/support/knowledge/en/2253549

The **SAP Secure Operations Map** is a 360° reference model for structuring SAP security, organised into **five layers** across 16 topics: **Organisation** (security awareness, governance, risk management); **Process** (regulatory compliance, data privacy and protection, audit and fraud management); **Application** (user and identity management, authentication and SSO, roles and authorisations, custom code security); **System** (security hardening, secure SAP code, security monitoring and forensics); and **Environment** (network security, OS/database security, client security). It is a framework for discussions, responsibilities, and solution mapping — not a product. The **SAP Security Baseline** is the minimum security standard all SAP systems must meet regardless of risk level. SAP provides a **Security Baseline Template** pre-filled with recommended requirements and values as a starting point for organisations to build their own customised baseline. Configuration & Security Analysis in SAP Cloud ALM and SAP Focused Run enables continuous automated compliance checking against the baseline. Organisations are encouraged to go beyond the baseline where critical business processes, regulatory requirements, or risk assessments demand higher controls.

---

## SAP Road Map Explorer

**Source:** https://roadmaps.sap.com | https://community.sap.com/t5/blog-posts-about-sap-websites/discover-how-to-use-sap-road-map-explorer-in-five-steps/ba-p/13515886

The **SAP Road Map Explorer** (available at roadmaps.sap.com) is an interactive tool for discovering SAP's planned, recently released, and upcoming product innovations. Users can filter by product, industry, business process, focus topic, or suite quality, and view the resulting innovations on a **Kanban board organised by quarter**. Key planning features: create and save personalised road maps under "My Road Maps"; share road maps via link or export to spreadsheet; view innovation detail cards with descriptions, benefits, and technical information; and track items as favourites. In November 2025, SAP added **notification support** (alerts for road map updates, new features, and timeline changes) and a dedicated **SAP Business AI road map** view. The Road Map Explorer is the primary tool for aligning release planning with SAP's innovation calendar, supporting both strategic planning (long horizon) and operational release governance (upcoming FPS/SPS content). It is directly linked from SAP for Me and SAP Cloud ALM as part of the integrated toolchain.

---

## SAP Enable Now (Transitioning to WalkMe)

**Source:** https://www.sap.com/finland/products/hcm/enable-now.html | https://community.sap.com/t5/human-capital-management-blog-posts-by-sap/embracing-the-future-navigating-the-transition-with-sap-enable-now-amp/ba-p/14121035

**SAP Enable Now** is SAP's digital adoption and user training platform for creating and delivering learning content — including e-learning, simulations, guided tutorials, quizzes, documentation, and in-app contextual guidance — for SAP and non-SAP applications. It has been used extensively for onboarding, change management adoption, and continuous user enablement during and after SAP transformations. **2025 transition note**: SAP has announced that SAP Enable Now is transitioning to **WalkMe** (which SAP acquired) as its go-forward digital learning solution. The March 2025 release was the last major feature update for Enable Now; renewals stop after April 2027, with mainstream maintenance until November 2030. The **new WalkMe-based solution** was expected to be generally available in Q4 2025, designed as an AI-first, in-the-flow-of-work learning platform. Until full migration, SAP Enable Now remains in production use for training content creation, simulation-based learning, and in-app performance support. In the L300 deck context, Enable Now is referenced as supporting the People dimension of innovation adoption in Section 4d.

---

## SAP Application Interface Framework (AIF)

**Source:** https://help.sap.com/docs/ABAP_PLATFORM_NEW/4db1676c3f114f119b500bd80ccd944d/d02c5cc67114450e848b74dfa6b11efb.html | https://support.sap.com/en/alm/sap-focused-run/expert-portal/integration-cloud-monitoring/sap-aif.html

The **SAP Application Interface Framework (AIF)** is SAP's standard framework for centralised integration monitoring and error handling within SAP systems. It provides a structured overview of interface messages generated during data processing, with drill-down to technical and business context, correction of data content, and reprocessing of failed messages. Core transaction codes include `/AIF/IFMON` (Interface Monitor) and `/AIF/ERR` (Monitoring and Error Handling), with a web UI available via `/AIF/ERR_WEB`. AIF supports monitoring of multiple interface types: IDoc, qRFC, tRFC, XML, synchronous log-based, and bgRFC. In **SAP S/4HANA Cloud Public Edition**, AIF is surfaced through the **Message Monitoring** app in the Communication Management business catalog. SAP Focused Run can consume AIF monitoring data across all major category types. SAP Cloud ALM's **Integration & Exception Monitoring** includes AIF Messages as a monitored content type, generating events for failures, grouped failures, warnings, and processing-time anomalies. AIF is referenced in the L300 deck as the recommended mechanism for integration monitoring and error resolution in the clean-core integration guidelines (Section 3).

---

## SAP Business AI and Joule

**Source:** https://news.sap.com/2025/04/sap-business-ai-release-highlights-q1-2025/ | https://help.sap.com/docs/joule/serviceguide/what-is-joule | https://news.sap.com/2024/10/sap-teched-copilot-joule-collaborative-capabilities-enterprise-ai/

**SAP Business AI** is the umbrella brand for AI capabilities embedded across SAP's portfolio, including Joule (SAP's generative AI copilot), embedded AI scenarios in individual applications, and the AI Foundation on SAP BTP. **Joule** is the primary user-facing interface, providing conversational interaction in natural language across SAP applications. Four interaction modes: **Informational** (Q&A using SAP Help Portal and customer document grounding); **Navigational** (direct navigation to apps, screens, and reports); **Transactional** (executing business tasks such as creating purchase requisitions, approving workflows, updating records); and **Analytical** (surfacing business insights and connecting to SAP Analytics Cloud). Joule is role- and context-aware, tailoring responses based on user role and company data. In October 2024, SAP introduced **collaborative AI agents** and in 2025 added **Joule Studio** for building custom agents, expanding to autonomous multi-agent orchestration. By Q3 2025, specialist agents covered finance, procurement, and supply chain. Q1 2025 saw Joule expanded to 11 languages. SAP targets 400+ embedded AI use cases across the portfolio in 2025.

---

## SAP Business Technology Platform (BTP)

**Source:** https://help.sap.com/docs/btp | https://community.sap.com/t5/technology-blog-posts-by-sap/explaining-sap-business-technology-platform-sap-btp-to-a-beginner-2025/ba-p/13557182 | https://news.sap.com/2025/05/sap-btp-innovations-powerful-ai-capabilities-developers-business-users-sap-business-suite/

**SAP Business Technology Platform (SAP BTP)** is the unified cloud platform that serves as the technical foundation for extending, integrating, automating, and building applications across SAP Business Suite. It comprises five capability pillars: **Application Development** (build new cloud-native apps and side-by-side extensions using low-code/no-code SAP Build, pro-code, or ABAP); **Automation** (process and workflow automation extending beyond the ERP core); **Integration** (SAP Integration Suite — connect SAP-to-SAP, SAP-to-non-SAP, and cloud-to-on-premise through API-centric, event-driven, and hybrid integration); **Data and Analytics** (SAP HANA Cloud, SAP Business Data Cloud, analytics and planning services); and **AI** (AI services, AI lifecycle management, Joule-related tooling, generative AI for developers). BTP is the **recommended platform for side-by-side extensibility** in clean-core architecture — extensions on BTP are fully decoupled from the S/4HANA core, upgrade-safe, and independent. In 2025, SAP added **agentic capabilities** including AI-assisted agent design, Agent-to-Agent (A2A) protocol, Model Context Protocol (MCP) support, and enterprise-grade agent monitoring. BTP underpins both the integrated toolchain and the clean-core extensibility model.

---

## SAP Integration Suite

**Source:** https://www.sap.com/india/products/technology-platform/integration-suite.html | https://help.sap.com/docs/integration-suite/sap-integration-suite/what-is-sap-integration-suite

**SAP Integration Suite** is SAP's cloud-based Integration Platform as a Service (iPaaS) on SAP BTP, consolidating application integration, API management, event-driven integration, B2B/EDI, and hybrid connectivity in a single platform. Key capabilities: **Cloud Integration** (design, deploy, and monitor integration flows between SAP and non-SAP systems using iFlows); **API Management** (publish, protect, govern, monitor, and retire APIs across their lifecycle with enterprise-grade security policies, rate limiting, and a Developer Hub for API discovery and self-service consumption); **Event Mesh** (event-driven architecture for real-time data and process events); **B2B Integration** (EDI and partner-managed integrations); and **Open Connectors** (200+ pre-built adapters for non-SAP SaaS systems). In 2025, SAP added AI-assisted development for integration scripts, AI-powered anomaly detection for API traffic, and in-iFlow LLM integration for AI-at-runtime scenarios. SAP Integration Suite is referenced in the L300 deck as the recommended approach for cloud-compliant integrations — using standard APIs, event-driven patterns, and avoiding traditional RFC/IDoc patterns where possible.

---

## SAP S/4HANA Release Management and Innovation Cycles

**Source:** https://help.sap.com/doc/819cdef021e44d7aad27b31c8bb1ebfc/2025/en-US/START_OP2025.pdf | https://www.sap.com/resources/embrace-agility-and-upgrade-for-success

SAP S/4HANA (Cloud Private Edition and on-premise) follows a **two-year major release cycle** beginning with S/4HANA 2023. Each major release is followed by **three Feature Package Stacks (FPS)** that deliver innovation on a roughly six-monthly cadence between major releases. **SAP S/4HANA 2025** was released in October 2025 with 7 years of mainstream maintenance (until December 2032). The clean-core operations principle of keeping systems current means: no older than 2 years behind on major releases; FPS and SPS currency tracked via SAP Cloud ALM Configuration & Security Analysis; **Age of Feature Pack Stacks** and **Age of Support Package Stack** are formal clean-core KPIs. The **SAP Readiness Check** tool assesses upgrade readiness before each upgrade. Release management should be treated as an ongoing governance discipline coordinating internal release schedules with SAP's FPS/SPS calendar, using the Road Map Explorer for forward planning and Tricentis for automated regression testing to reduce upgrade risk. For SAP S/4HANA Cloud Public Edition, updates are deployed automatically on a quarterly cycle, removing the upgrade burden from customers.

---

## SAP Technical Debt and Custom Code Remediation

**Source:** https://www.sap.com/resources/technical-debt-guide | https://community.sap.com/t5/technology-blog-posts-by-sap/abap-extensibility-guide-clean-core-for-sap-s-4hana-cloud-august-2025/ba-p/14175399 | https://www.sap.com/mena/use-cases/joule-assistant/custom-code-assistant

SAP's clean-core approach to technical debt centres on a **four-level extensibility maturity model**: **Level A** (released APIs only, ABAP Cloud on-stack or side-by-side on BTP — fully upgrade-safe, target for all new development); **Level B** (classic APIs, broader scope but with some upgrade risk); **Level C** (internal object access, meaningful upgrade risk, remediation priority); **Level D** (explicitly non-recommended extensions, highest risk). The remediation sequence recommended for 2025: inventory and classify custom code by clean-core level and business criticality; remove obsolete/unused code first; refactor needed logic to ABAP Cloud using released APIs, CDS views, and RAP patterns; move hard-to-clean logic side-by-side to BTP where lifecycle independence makes it safer; track exceptions and residual debt in ATC governance dashboards. The **Custom Code Assistant** (a Joule-powered tool) provides largely autonomous analysis, classification, and mass remediation. Technical debt governance uses the SSB for oversight and SAP Cloud ALM to track non-compliant requirement counts and remediation progress across innovation cycles.

---

## SAP DevOps and Agile Delivery (SAP Cloud ALM + CI/CD)

**Source:** https://help.sap.com/docs/btp/sap-business-technology-platform/continuous-integration-and-delivery-ci-cd | https://support.sap.com/content/dam/support/en_us/library/ssp/alm/sap-cloud-alm/SAP_Cloud_ALM_Functional_Overview.pdf | https://sapinsider.org/topic/sap-application-development-integration/sap-release-management/

SAP's 2025 DevOps model integrates **CI/CD pipelines** for automated build-test-deploy, **SAP Cloud Transport Management** for controlled change propagation, and **SAP Cloud ALM** for change and deployment management, test orchestration, and cross-landscape governance. The recommended flow: develop in Git with automated ATC/quality checks; build and test via SAP CI/CD Service (predefined pipelines for CAP, ABAP, SAPUI5/Fiori, and BTP extensions); hand qualified artifacts to Transport Management for controlled promotion through environments; use SAP Cloud ALM to coordinate release timelines, link requirements to changes to deployments to test results, and maintain end-to-end traceability. SAP Cloud ALM's **Release Management** capability orchestrates the production release; **Change and Deployment Management** plans and executes propagation; **Requirements Management** links requirements to user stories, test cases, defects, and deployments within a release. The **DevOps Three Ways** principle (optimise end-to-end flow; shorten feedback loops; build a culture of continuous experimentation) is referenced in the L300 deck as the foundational operating model for Section 4e agile delivery. Tricentis provides the automated testing layer integrated into the pipeline.
