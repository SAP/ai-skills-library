# Clean Core Extensibility

Expert guidance on designing, measuring and governing SAP Clean Core extensions.

**Skill ID:** `clean-core-extensibility`

**Release:** `metadata.version` in [SKILL.md](SKILL.md), synchronized with the plugin and all skills.

## What it covers

- Extension levels A–D, ABAP Cloud and on-stack versus side-by-side choices.
- ATC setup, released APIs, SAP API policy and Get Clean / Stay Clean patterns.
- Extensibility KPIs, Governance & Maturity practices and tool recommendations.
- SAP Build, Joule Studio and extension governance through the Solution Standardization Board.

## Installation

Upload `clean-core-extensibility.zip` as one skill to your marketplace or AI tool. For a
directory-based installation, unpack it into `clean-core-extensibility/`, with `SKILL.md` directly
inside. Use the skill ID as the marketplace identity and `metadata.version` as the upload version.
The package includes this README, instructions, knowledge and its changelog.


## Usage

- "How do I classify an extension into Clean Core levels A–D?"
- "When should we use an on-stack extension rather than a side-by-side app?"
- "Which ATC checks and governance practices support our Get Clean plan?"

Mention the skill by name, or let a host that supports skill discovery select it.
Answers are grounded in bundled references and cite their sources.

## Requirements and related skills

Requires an Agent Skills-compatible host that can read the bundled Markdown files. No other
skill is required. `clean-core-general` is the optional central skill for cross-principle
context. `clean-core-extensibility-atc-assessment` is the optional tool for an HTML dashboard
from actual ATC results. Other principle experts are optional for related questions.
Handoffs depend on host support and companion availability.

## Limitations and further details

This is a knowledge skill: it does not itself run an ATC assessment, generate an HTML dashboard,
or implement changes in an SAP system. See [SKILL.md](SKILL.md) for detailed scope and instructions,
and [CHANGELOG.md](CHANGELOG.md) for release history.
