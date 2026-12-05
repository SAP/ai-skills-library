# Clean Core General

The central entry point for SAP Clean Core questions spanning the five principles:
Extensibility, Integration, Data, Business Processes and Operations.

**Skill ID:** `clean-core-general`

**Release:** `metadata.version` in [SKILL.md](SKILL.md), synchronized with the plugin and all skills.

## What it covers

- Clean Core fundamentals, business value and how to start a Clean Core journey.
- Cross-principle KPIs and the Governance & Maturity Assessment framework.
- The RISE with SAP Methodology Dashboard in SAP Cloud ALM, its views and setup.
- Suggestions for the relevant expert skill when a question requires deeper guidance.

## Installation

Upload `clean-core-general.zip` as one skill to your marketplace or AI tool. For a directory-based
installation, unpack it into `clean-core-general/`, with `SKILL.md` directly inside that directory.
Use the skill ID as the marketplace identity and `metadata.version` as the upload version.
The package includes this README, instructions, knowledge and its changelog.


## Usage

- "What is SAP Clean Core, and how do the five principles fit together?"
- "How should we start a Clean Core journey and measure progress?"
- "Explain the System View and Operations View of the RISE Dashboard."

Mention the skill by name, or let a host that supports skill discovery select it.
Answers are grounded in bundled references and cite their sources.

## Requirements and related skills

Requires an Agent Skills-compatible host that can read the bundled Markdown files. No other
skill is required. The five principle experts and `clean-core-extensibility-atc-assessment`
are optional companions. Handoffs require host support and an installed companion; otherwise
this skill explains gaps and recommends the companion without claiming to have invoked it.

## Limitations and further details

This is an overview and cross-cutting knowledge skill, not a replacement for deep principle
expertise or a tool that assesses your SAP system. See [SKILL.md](SKILL.md) for detailed scope
and instructions, and [CHANGELOG.md](CHANGELOG.md) for release history.
