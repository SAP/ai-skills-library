---
name: find-sap-skills
description: Discover and install SAP agent skills from the public SAP Skills Registry at skills.cloud.sap. Use this when the user asks "how do I do X" for an SAP task (ABAP, CAP, Fiori/UI5, BTP, HANA, S/4, CX, etc.), says "find a skill for X", "is there an SAP skill that can...", wants to browse skills.cloud.sap, or is looking for a Joule / Claude Code skill to install. Searches the live registry, filters by relevance, surfaces the security verdict for each skill, and hands the user a ready-to-run install command.
---

# Find SAP Skills

This skill helps you discover and install skills from the **SAP Skills Registry**, the public catalog behind **[skills.cloud.sap](https://skills.cloud.sap)**. Skills are modular packages that extend Joule and Claude Code with SAP-specific knowledge, workflows, and tools.

## When to Use This Skill

Use this skill when the user:

- Asks "how do I do X" where X is an SAP task that might have a ready-made skill (ABAP, CAP/CDS, Fiori/UI5, BTP, HANA, S/4, CX/Commerce, Integration Suite, etc.)
- Says "find a skill for X", "is there an SAP skill for X", or "search skills.cloud.sap"
- Wants to browse or install skills for **Joule** (Desktop/Web) or **Claude Code**
- Expresses interest in extending their agent with SAP capabilities

## The registry is public: no auth, no checkout needed

The catalog is served as a static JSON file, reachable by anyone:

```
https://skills.cloud.sap/registry/skills.json
```

This is the single source of truth. **Always query it live**. Do not rely on a local checkout or memorized listings; the catalog changes as skills are added, updated, and re-scanned. Companion endpoints exist for the other artifact types:

- `https://skills.cloud.sap/registry/skills.json`: skills
- `https://skills.cloud.sap/registry/mcp-servers.json`: MCP servers
- `https://skills.cloud.sap/registry/plugins.json`: Claude Code plugins
- `https://skills.cloud.sap/registry/marketplaces.json`: plugin marketplaces

## How to Help Users Find Skills

### Step 1: Understand what they need

Identify the SAP **domain** (e.g. ABAP, CAP, Fiori) and the specific **task** (e.g. write unit tests, scaffold a service, review code). Turn that into one or two keywords for matching.

### Step 2: Fetch the registry and search

Fetch the live JSON and filter it. Match the query, case-insensitively, against the `name`, `description`, and `tags` fields. Save the JSON to a temporary file first and filter it locally with `jq`; never pipe downloaded content into an interpreter. The search term is passed to `jq` as data (`--arg`), so it is never part of the filter program:

```bash
tmp="$(mktemp)"
curl -fsSL --proto '=https' -o "$tmp" "https://skills.cloud.sap/registry/skills.json"
jq -r --arg q 'SEARCH_TERM' '
  ($q | ascii_downcase) as $needle
  | .[]
  | select(
      [(.name // ""), (.description // ""), ((.tags // []) | join(" "))]
      | join(" ") | ascii_downcase | contains($needle)
    )
  | "\(.checks.skillspector.verdict // "UNSCANNED")  \(.party // "unknown")  \(.name // .id)",
    "   \(.npxInstallSnippet // "(no CLI install snippet)")"
' "$tmp"
rm -f "$tmp"
```

Replace `SEARCH_TERM` with the keyword, keeping the single quotes around it. Use plain keywords only (letters, digits, spaces, hyphens); never put quotes, `$`, backticks or other shell characters into it. If nothing matches, broaden it (try a synonym or the bare domain, e.g. `abap` instead of `abap unit testing`). If `jq` isn't available, fetch the URL with your web-fetch tool and filter the entries yourself the same way.

### Step 3: Read the security verdict (mandatory)

Every skill carries a security scan under `checks.skillspector.verdict`. **Never recommend a skill without reporting its verdict**, and lead with it:

| Verdict          | Meaning                                          | How to present it                                              |
| ---------------- | ------------------------------------------------ | -------------------------------------------------------------- |
| `SAFE`           | Scan found no concerning behavior                | Recommend normally.                                            |
| `CAUTION`        | Scan flagged something worth a human look        | Surface it; tell the user to review before installing.        |
| `DO_NOT_INSTALL` | Scan found a high-severity issue                 | **Do not recommend.** Mention it exists but was flagged unsafe. |
| missing/`UNSCANNED` | Not yet scanned                               | Treat as unverified; flag the absence of a scan.               |

A meaningful share of the catalog is flagged `DO_NOT_INSTALL`; filtering on the verdict is the whole point, so do it.

### Step 4: Weigh trust signals

Beyond the scan, use these fields to rank results:

- **`party`**: `first-party` (SAP-owned) outranks `third-party` (community).
- **`trustLevel`**: e.g. `sap-certified` > `community`.
- **`tier`**: `open` vs. restricted availability.
- **`author`**: a named human is a better sign than an anonymous submission.

Prefer `SAFE` + `first-party` skills; be explicit when recommending anything `third-party` or `CAUTION`.

### Step 5: Present options to the user

For each relevant skill, give the user:

1. **Name** and a one-line summary of what it does (`name`, `businessOutcome` or `description`).
2. **Security verdict** and **party/trust** (from Steps 3-4).
3. **How to install** (see Step 6).
4. A link to learn more: `https://skills.cloud.sap`.

Example response:

```
Found a good match:

**ABAP Unit Testing** | SAFE | third-party (community)
Guidance and patterns for writing ABAP Unit tests.

Install for Claude Code:
  npx skills@1.11.0 add <owner>/<repo> --skill abap-unit-testing

Or install from Joule (Desktop or Web): see skills.cloud.sap.
```

### Step 6: Offer to install

Each skill lists its supported install methods in `installationCommands` and a ready CLI string in `npxInstallSnippet`.

- **Claude Code / CLI:** run the `npxInstallSnippet` with the `skills` CLI pinned to a known version by adding `@1.11.0` to the package name, e.g.
  ```bash
  npx skills@1.11.0 add <owner/repo> --skill <skillName>
  ```
  Pinning keeps a compromised or unexpected new release of the CLI from running on the user's machine. If the user wants a newer CLI, confirm the version with them first.
- **Joule Desktop / Joule Web:** when `installationCommands` includes a `joule-desktop` or `joule-web` type, direct the user to install it from the skill's page on **skills.cloud.sap** (these are one-click in Joule, not a shell command).

Only run an install after the user confirms, and only for a skill whose verdict is `SAFE` (or `CAUTION` with an explicit go-ahead). Never auto-install a `DO_NOT_INSTALL` skill.

## When No Skills Are Found

If nothing relevant exists in the registry:

1. Say plainly that no matching SAP skill was found on skills.cloud.sap.
2. Offer to help with the task directly using your general capabilities.
3. If it's a recurring SAP need, point the user to **skills.cloud.sap** for how to author and submit their own skill to the registry.
