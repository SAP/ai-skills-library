# L300 Operations Deck — S5: Performance of Effective IT Operations

**Source deck:** Clean Core Operations – L300 | SAP1268919 | Published November 2025
**Covers:** Slides 29–33, 56–60, 62–64, 66–70, 72–74, 76–77
**Sections:** Section 4c (Operational efficiency + Secure operations), Section 4e (Agile delivery and DevOps), Section 4f (Technical debt)

---

## Section 4c: Performance of Effective IT Operations

### Slide 29 — Four Principle-Specific Focus Areas

1. **Operational efficiency** — embed and measure operational efficiency and excellence of SAP Business Suite
2. **Secure operations** — build your landscape in accordance with SAP's security baseline
3. **Agile delivery and operational excellence (DevOps)** — increase agility in speed and quality of innovation adoption
4. **Track and reduce technical debt** — ensure requirements are tracked and, when not clean-core compliant, considered for future innovation projects

### Slide 30 — Operational Efficiency (Detail)

- Leverage the integrated toolchain
- Utilize the RISE with SAP Methodology
- Understand key responsibilities and ownerships of customer and partner teams
- Manage technical landscape, performance, integration, and system resources
  - Note: SAP takes care of resources for SaaS solutions; customers still manage resources on custom SAP BTP apps
- Ensure quality of service to the business by extending monitoring and alerting from a business and technical perspective
- Similar approaches required across all aspects of the solution: SaaS, PaaS, IaaS, etc.

### Slide 31 — Secure Operations (Summary)
- Adopt at least the **minimum security adherence** according to the SAP security baseline
- Adopt practices with regard to the **SAP Secure Operations Map**
- Assess needs beyond the minimum baseline level in accordance with business needs

### Slide 32 — Agile Delivery and Operational Excellence (Detail)

**DevOps — build the organization, processes, and tools to:**
- Discover, analyze, design, implement, and operate your SAP Business Suite
- Increase velocity and quality of change, efficiency in deploying innovations, speed of response to issues, and reliability of SAP Business Suite
- Delivery processes include: change and deployment management; test planning, execution, and automation; increased test coverage and automation
- Increase innovation rate, frequency of deployment, and reduction of incidents; improve technical performance and data consistency
- Continuously improve the delivery of IT operations as a service to the business

### Slide 33 — Track and Reduce Technical Debt (Detail)

- Continuously manage and revisit requirements during all future transformations to standardize with new capabilities as they become available
- Establish cross-principle requirements management, in tandem with continuous innovation via the Solution Standardization Board
- Measure and track to continuously improve in line with the SAP product road map

---

### Slides 56–60 — Operational Efficiency: Detail

#### Slide 56 — Manage Technical Landscapes and System Resources

Three core tools and their roles:

| Tool | Role |
|---|---|
| **SAP Cloud ALM** | Design, test, and deploy solution; monitor application and process landscape for business continuity; run continuous innovation projects |
| **SAP LeanIX** | Analyze as-is technical architecture, dependencies, and risks; design and document target architecture; maintain IT landscape maps, track initiatives, monitor application landscape for improvement potential |
| **SAP Signavio** | Analyze current processes; design and publish target business process model; monitor processes for continuous improvement, automation, and recommendations |

These products enable an end-to-end, data-driven transformation approach and facilitate collaboration between business and IT on target state and transition path, with visibility throughout the enterprise stack.

**When to consider:** Efficient landscape and resource management using the integrated toolchain should be considered at all phases.

---

#### Slide 57 — Execute the RISE with SAP Methodology Collaboratively

**Collaboration model — key partner roles:**

| Role | Contribution |
|---|---|
| **Enterprise Architects** | Design a transformation journey fitting the customer's pace and aligned to unique business needs |
| **Onboarding Advisors** | Prepare the team for transformation through project setup and enablement using RISE with SAP Methodology, clean core strategy, and the integrated toolchain |
| **Transformation Preparation Service** | SAP experts jump-start the journey: set up critical tools, build a tailored road map, establish governance models |
| **Qualified Partners** | RISE with SAP Methodology expertise; deliver functional and technical consulting through unique offerings |

> *"Operations requires significant partnership between SAP (during the RISE with SAP journey and additional services), partners (solution integrators, AMS providers), and the customer IT and business teams who own how the business runs."*

**When to consider:** Continuous throughout the project lifecycle.

---

#### Slide 58 — Define Clear Roles and Responsibilities

**Key topics:**
- **Clarity on responsibilities** — varying responsibilities across the entire SAP Business Suite; the customer is the overall owner of the process and application layer
- **RISE with SAP coverage** — comes with a defined standard service scope and the possibility to extend through additional service packages. Operational roles that will become obsolete, change, or are still required should be identified early.
- Understanding what is in/out of scope for each team, and the overall governance and engagement framework reduces risk, improves service quality and compliance, and enables effective collaboration

**When to consider:** Continuous throughout project lifecycle; may have different requirements per project phase based on contractual arrangements.

---

#### Slide 59 — Ensure Service Quality Through Monitoring, Alerting, and Event Management

**What it is:** Proactively observing system performance, detecting irregularities, and ensuring rapid response to potential issues.

- **Monitoring** — continuous collection of metrics and logs
- **Alerting** — notifies stakeholders when thresholds or anomalies occur
- **Event management** — consolidates and prioritizes alerts to streamline incident handling and maintain system stability

**SAP ALM platform options:**

| Platform | Status |
|---|---|
| **SAP Cloud ALM** | Primary ALM platform — recommended |
| **SAP Focused Run** | Primary ALM platform for large/complex landscapes — recommended |
| **SAP Solution Manager** | Mature ALM platform; transitions out of mainstream maintenance from end of 2027 |

**Recommendation:** All customers should plan to move to SAP Cloud ALM / SAP Focused Run unless SAP Solution Manager-specific functionality is required. SAP Focused Run can be directly integrated with SAP Cloud ALM for operations monitoring.

**When to consider:** All ALM platforms can be used in the Run phase; monitoring concept should be designed and implemented in the Discover/Realize phases.

---

#### Slide 60 — Align Processes with Business Needs Across SAP Business Suite

**Key topics:**
- **Start with the process and defined business criticality** — use SAP Signavio and SAP Cloud ALM end-to-end flows to monitor KPIs, SLAs, owners, and event management standard operating procedures
- **Tailor governance and RACI** — clarify who runs what (customer, partner, SAP, hyperscaler) with model-specific runbooks and escalation workflows
- **Monitor and manage integrations** — using SAP Application Interface Framework and SAP Cloud ALM
- **Manage landscapes and performance** — sizing, autoscaling, capacity, HA/DR, and resilience tested end-to-end
- **Run joint operations** — collaborate with SAP; shared KPIs, observability (SAP Cloud ALM/SAP Focused Run), service reviews, continuous improvement
- Tailor all elements to whether capabilities are SaaS, PaaS, or IaaS — model-appropriate governance, integration, and operations

**When to consider:** Primarily focused in the Run phase; detailed planning in Explore and Realize; key requirements captured during design.

**Toolchain relevance:** Full integrated toolchain; core tools include SAP Signavio and SAP Cloud ALM.

---

### Slides 31 & 62–64 — Secure Operations (Detail)

#### Slide 62 — Adopt SAP's Minimum Security Standards (Security Baseline)

**What it is:** An SAP security baseline is a regulation on minimum security requirements to be fulfilled for all SAP systems in an organization. These requirements are general best practices and apply to all systems regardless of risk assessments or security level.

**Sources for a security baseline:**
- SAP recommendations (e.g. security chapter of SAP EarlyWatch Alert, note 863362, SAP Security Optimization Service)
- SAP documentation (product-specific security guides on help.sap.com, security whitepapers, security notes)
- Organization-specific guiding documents (overall security policy, IT security policy)
- Additional requirements or explicit deviations

**SAP Security Baseline Template:** A template document provided by SAP on how an organization-specific SAP security baseline could be structured. Pre-filled with selected baseline-relevant requirements and corresponding concrete values as recommended by SAP.

**When to consider:** All phases; ongoing security baseline monitoring in Run phase.

**Toolchain relevance:** SAP Cloud ALM and SAP Focused Run — Configuration & Security Analysis.

---

#### Slide 63 — Follow SAP's Secure Operations Map

**What it is:** A reference model to structure the broad area of security, focused on the operational aspects — i.e. the tasks and considerations a customer or service provider must take into account to maintain and operate systems in a secure manner. Specific to SAP systems but applicable to non-SAP realms.

**Five dimensions of the SAP Secure Operations Map:**

| Dimension | Focus areas |
|---|---|
| **Organization** | Awareness, security governance, risk management |
| **Process** | Regulatory process compliance, data privacy & protection, audit & fraud management |
| **Application** | User & identity management, authentication & SSO, roles & authorizations, custom code security |
| **System** | Security hardening, secure SAP code, security monitoring & forensics |
| **Environment** | Network security, operating system & security, client security |

**When to consider:** All phases.

**Toolchain relevance:** SAP Cloud ALM and SAP Focused Run — Configuration & Security Analysis.

---

#### Slide 64 — Go Beyond Baseline Where Needed

**What it is:** Organizations can create a customized security baseline template in two ways:
1. Modify the SAP security baseline template to their needs (change, add, or remove requirements and values)
2. Create a separate document describing the deviations from the template

**Why a separate document:** Provides clear documentation for transparency of specific deviations — including the decision rationale and owner. Keeps the number of deviations as low as possible and ensures easier adaptability to new versions of the SAP security baseline template.

**When to consider:** All phases; security should be considered from the start of transformation.

---

## Section 4e: Implement Agile Delivery and Operational Excellence (DevOps)

### Slides 66–70 — Agile Delivery: Detail

#### Slide 66 — Streamline Processes and Tools for SAP Business Suite Operations

- **RISE with SAP Methodology** enables customers to run their business after the core transformation, leveraging tools, guidance, and assets delivered during and beyond the transformation journey
- **Integrated toolchain** paves the journey from assessment to monitoring: reducing risk, automating tasks, ensuring compliance, accelerating adoption
- **Simplify processes** — standardize routine IT tasks (system monitoring, transport management); reduce manual effort through automation
- **Governance and monitoring** — proactive monitoring to identify issues and enable continuous improvement; track KPIs including system availability, incident response times, and operational costs

**When to consider:** Relevant for all phases; mainly consider streamlining in the Explore phase during fit-to-standard workshops and in the Run phase for continuous improvement.

---

#### Slide 67 — Boost Speed, Quality, and Consistency of Innovation

**Key topics:**
- **SAP Activate embedded in RISE with SAP Methodology** — agile, phased methodology with best practices, guided configuration, and accelerators that accelerate implementation
- **Innovations via SAP BTP** — build and extend applications side-by-side for flexibility and speed
- **Keep the core clean and standardized** — adopt SAP standard processes where possible to reduce technical debt and enable faster adoption of SAP innovations
- **Automate testing and change management** — use Tricentis solutions and SAP Cloud ALM to streamline testing, ensure quality, and manage continuous change
- **Adopt continuous delivery practices** — agile delivery models, DevOps, and CI/CD to implement innovations faster and reduce deployment risk

**When to consider:** Critical in Explore phase when innovation opportunities are identified; essential in Realize and Deploy phases when innovations are built, tested, and released.

**Toolchain relevance:** SAP Cloud ALM, SAP BTP, Tricentis solutions, SAP Signavio, SAP LeanIX, SAP for Me Road Map Viewer.

---

#### Slide 68 — Improve Test, Execution, and Automation Strategies

**Key topics:**

| Capability | Detail |
|---|---|
| **Test orchestration** | Strategic management including test plans, resource allocation, KPI monitoring, defect management, tool integration |
| **Manual test execution** | Design, document, and manually execute test cases |
| **Automated test execution** | Script, schedule, and run tests automatically — often integrated with CI/CD for continuous testing |
| **Additional test features** | Impact analysis for changes; specialized execution environments |

**Approach:** Validate only through released APIs/events; automate a lean test pyramid; enforce CI/CD quality gates and transport automation; release progressively — smaller, safer changes aligned to clean core, reducing upgrade risk.

**When to consider:** Begin in Explore phase; iteratively enhance throughout Realize and Deploy.

**Toolchain relevance:** SAP Signavio, SAP LeanIX, SAP Cloud ALM, Tricentis solutions.

---

#### Slide 69 — Accelerate Release Cycles and Reduce Technical Risk

**What a release cycle is:** A recurring schedule and process for packaging, testing, approving, and deploying changes from development to production.

**Key capabilities in SAP Cloud ALM:**
- **Release management** — orchestrate release of changes to production
- **Change and deployment management** — plan and execute releases, monitor progress, manage deployment tasks
- **Requirements management** — link requirements, user stories, tasks, test cases, defects, changes, and deployments to a specific release
- **Test management** — test plans, manual and automated test execution, defect tracking, coverage reporting

**When to consider:** Relevant for all phases; accelerating release cycles should be planned early and maintained throughout.

**Toolchain relevance:** SAP Cloud ALM.

---

#### Slide 70 — Optimize IT Operations as a Business-Aligned Service

> *"Every business is a digital business." — SAP S/4HANA Cloud implementations are not "IT projects" — they are an opportunity to engage in business transformation supported by a flexible, innovation-ready IT infrastructure.*

**Key topics:**
- **Business transformation** — differentiate/innovate where required; standardize the core via clean core approach; reduce opportunity cost of slower feature delivery; manage transformation in parallel to micro-innovations
- **Digital delivery** — become a business enabler and innovation driver; support changing business models; ensure TCO transparency; manage hybrid landscapes
- **Customer Centre of Expertise (cCOE)** — establish standards for People, Processes, Tools, Organization, Governance, Architecture, Innovation & Strategy to ensure business and IT are fully aligned
- All elements of business & IT, including roles, relationships, and interactions, must be clearly defined at an organizational level

**When to consider:** Relevant for all phases.

---

## Section 4f: Track and Reduce Technical Debt

### Slides 72–74 — Technical Debt: Detail

#### Slide 72 — Regularly Review and Update Non-Compliant Requirements

**What a non-compliant requirement is:** A requirement that violates any of the clean core principles. Examples: core modifications, using unreleased or deprecated objects, bypassing standard controls/operations.

**Key topics:**
- **Requirement-driven implementation** — prioritized business needs determine scope, configuration, and extensions; full traceability from each requirement to standard feature or road map innovation
- **Modern extensibility and DevOps** — turn non-compliant requirements into clean, side-by-side extensions with automated testing and CI/CD; reduces upgrade risk and accelerates delivery
- **Business agility** — easier to adopt new features quickly without rework
- **Governance** — use SAP Cloud ALM to manage requirements, decisions, and tasks; monitor and track non-compliant requirement count; maintain ability to standardize when possible
- **Exception management** — define exceptions with owners, exit criteria, and decommission timelines

**Phase guidance:** Identify early (Discover/Prepare) → convert to standard/released extensions or approve gaps (Explore) → reassess exceptions (Realize) → remediate, defer, or formally accept (Deploy) → retire exceptions as new standard features arrive (Run).

**Toolchain relevance:** SAP BTP, SAP Cloud ALM.

---

#### Slide 73 — Measure and Improve with the SAP Product Road Map

**What the SAP product road map is:** Highlights innovations and provides a robust planning horizon to help detail a customer's transformation journey. Covers SAP S/4HANA Cloud, SAP SuccessFactors, and more; helps customers and partners plan, prioritize, and share tailored road map views.

**Key topics:**
- **Strategic KPI alignment** — map road map innovations to business outcomes; define and track targets and baselines
- **Process performance and continuous improvement** — leverage road map items for process mining and embedded analytics; measure cycle times, throughput, defects; prioritize improvements
- **AI and automation** — plan for new AI/automation features
- **Release and upgrade planning** — use road map visibility to prepare for upcoming release waves and maintenance changes; leverage SAP Readiness Check and Maintenance Planner Agent
- **Operations** — plan adoption of SAP Cloud ALM enhancements (business process monitoring, health monitoring, job and integration monitoring) to track SLAs across processes and systems
- **Collaboration and governance** — shared road map views align business and IT on measurable outcomes, milestones, and accountability for continuous improvement

**When to consider:** Relevant for all phases; ensures continuous alignment between business goals, scope, and latest SAP product innovations.

**Toolchain relevance:** SAP Cloud ALM, SAP for Me → SAP Road Map Viewer.

---

#### Slide 74 — Use the Solution Standardization Board for Governance (Run Phase)

In the context of managing technical debt, the SSB is an **ongoing entity** that continuously reviews process deviations with a focus on bringing them back to standard.

**Key topics:**
- Manage maintenance and innovation cycles after go-live to uphold the fit-to-standard mindset
- Adopt the same methodology for all new incoming requirements
- Review existing accrued technical debt (e.g. where no standard capability existed during a project) and evaluate back-to-standard possibilities when a new requirement modifies an existing process
- The SSB plays a crucial role in preparing for regular system upgrades by providing transparency on deviations from standard and driving back-to-standard activities
- The SSB conducts system audits and keeps track of progress in the runbook

**When to consider:** One of the key components of the Run phase; an entry point to following innovation projects and cycles.

**Toolchain relevance:** SAP Cloud ALM — to review design decisions and requirements during ongoing innovation cycles.

---

## Appendix: Simplify DevOps and IT Operations (Slide 76)

Additional guidance on simplifying DevOps and IT operations available in the L300 appendix.

**IT Transformation: Aligning the Elements (Slide 77)** — reference: "The DevOps Handbook, Second Edition", Kim et al.
