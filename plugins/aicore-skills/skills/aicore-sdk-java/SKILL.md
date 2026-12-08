---
name: ai-core-sdk-java
description: >
  Generate working Java boilerplate for SAP GenAI Hub using the SAP AI SDK for Java
  (com.sap.ai.sdk). Covers chat completion, streaming, multi-turn conversations,
  prompt templates, content filtering, data masking, embeddings, RAG/grounding,
  prompt registry, and Spring Boot streaming.
  WHEN: user asks for Java or Kotlin code that calls a GenAI Hub model, wants a Java
  starter project, asks how to use com.sap.ai.sdk in their app, or asks how to
  integrate AI Core into a Spring Boot or plain Java application.
  DO NOT USE FOR: JavaScript/TypeScript code — use `ai-core-sdk-js`; Python code —
  use `ai-core-sdk-python`; managing deployments — use `aicore-lifecycle-management`;
  credential setup — use `aicore-admin-resources`.
compatibility: Requires Java 17+ and Maven or Gradle. Supports SAP AI SDK for Java v1.x and v2.x (v2.0.0+). Assets are v2 code. v1 patterns are in references/SDK_JAVA.md. Migration guide at references/MIGRATION.md.
---

## Sources & Fallback

**First, detect the SDK version** (see Rule 8). The source chain differs by version.

**If the user is on v1** (version starts with `1.` or imports contain `OrchestrationPrompt`):
- Skip assets (all v2) and skip Context7 (live docs are v2-only)
- Go directly to the **v1 sections** in `references/SDK_JAVA.md`
- For migration questions: load `references/MIGRATION.md`

**If the user is on v2** (version starts with `2.` or imports contain `PromptTemplate`),
resolve answers in this priority order:

1. **Assets** (`assets/` directory) — check for a matching template first and serve it
   directly. All assets are v2 code. Always available offline and contain runnable, tested code.
2. **Context7 MCP** — if no asset matches, fetch live docs via Context7:
   `resolve-library-id: SAP/ai-sdk-java`, then `get-library-docs`.
   Context7 returns the most up-to-date API shapes straight from the repo.
   Silently fall back to step 3 if Context7 is not installed.
3. **`references/SDK_JAVA.md`** — offline reference for v2 patterns.
   Use this rather than guessing.
4. **`references/MIGRATION.md`** — class/method mapping table for v1 → v2 upgrades.

**Do not fabricate class names, method signatures, or config shapes.** If none of the
sources cover the question, say so and point the user to
https://sap.github.io/ai-sdk/docs/java/overview directly.

---

## Rules

0. **Language guard — check this first.** If the user asks for JavaScript, TypeScript, or Node.js code: do NOT generate any code. Immediately invoke `ai-core-sdk-js` and stop. This skill covers Java and Kotlin only.
1. If no deployment exists, invoke `aicore-lifecycle-management` to list or create one before generating code.
2. Always include credential guidance in generated code comments; link to [Connecting to AI Core](https://sap.github.io/ai-sdk/docs/java/connecting-to-ai-core) for setup details.
3. Use `OrchestrationAiModel` constants (e.g. `OrchestrationAiModel.GPT_41_MINI`) — never raw model name strings.
4. Always use `OrchestrationClient` as the primary client for chat, streaming, embeddings, grounding, and filtering. `OpenAiClient` (`openai` artifact) is only for direct OpenAI proxy use cases — do not recommend it for general chat.
5. Streaming has two distinct APIs — use each correctly:
   - **`OrchestrationClient` streaming in a Spring Boot controller**: always use `ResponseBodyEmitter` + `ThreadContextExecutors.getExecutor().execute()` to forward deltas. Never use `SseEmitter`, `Thread.ofVirtual()`, or expose a raw `Flux` from the controller.
   - **Spring AI `ChatModel.stream()` (`OrchestrationChatModel` / `OpenAiChatModel`)**: this method is part of the Spring AI `ChatModel` interface and legitimately returns `Flux<ChatResponse>`. Composing the `Flux` directly (e.g. `.doOnNext(…).blockLast()`) is correct — do not replace it with `ResponseBodyEmitter`.
6. Gather these details before generating code — ask only for what the user hasn't provided:
   - **SDK version**: v1.x or v2.x? (check pom.xml or imports — see Rule 8)
   - **Use case**: chat / streaming / multi-turn / embeddings / grounding / filtering?
   - **Model**: offer to invoke `genai-hub-foundation-models` to list available ones
   - **Build tool**: Maven or Gradle?
   - **Framework**: plain Java / Spring Boot?
7. For SDK bugs or unexpected runtime behavior: acknowledge the issue, share only verified workarounds from the assets or reference docs, and direct the user to https://github.com/SAP/ai-sdk-java/issues. Do not speculate about SDK internals or diagnose bugs not covered by a source above.
8. **Detect SDK version before generating code.** Look at the user's `pom.xml` or imports:
   - If version starts with `2.` or imports contain `PromptTemplate` → generate **v2 patterns** (use assets or v2 sections in `references/SDK_JAVA.md`).
   - If version starts with `1.` or imports contain `OrchestrationPrompt` → generate **v1 patterns** (use v1 sections in `references/SDK_JAVA.md`). Do **not** silently upgrade to v2.
   - If the user explicitly asks to migrate from v1 to v2 → load `references/MIGRATION.md` and walk through the class/method mapping table side by side.
   - If ambiguous, ask: "Are you using SAP AI SDK v1 or v2? (check the `orchestration` version in your pom.xml)"

---

## Asset Map

All assets are v2 code. For v1 patterns, use the v1 sections in `references/SDK_JAVA.md`.

| Use case                               | Template                                       | Dependency                          |
| -------------------------------------- | ---------------------------------------------- | ----------------------------------- |
| Chat via `OrchestrationClient`         | `assets/ChatOrchestration.java`                | `com.sap.ai.sdk:orchestration`      |
| Streaming via `OrchestrationClient`    | `assets/StreamingOrchestration.java`           | `com.sap.ai.sdk:orchestration`      |
| Multi-turn conversation                | `assets/MultiTurnOrchestration.java`           | `com.sap.ai.sdk:orchestration`      |
| Text embeddings                        | `assets/EmbeddingsOrchestration.java`          | `com.sap.ai.sdk:orchestration`      |
| RAG / vector store grounding           | `assets/GroundingOrchestration.java`           | `com.sap.ai.sdk:orchestration`      |
| Prompt Registry templates              | `assets/PromptRegistryOrchestration.java`      | `com.sap.ai.sdk:orchestration`      |
| Content filtering (Azure + LlamaGuard) | `assets/FilteringOrchestration.java`           | `com.sap.ai.sdk:orchestration`      |
| Data masking (DPI anonymization)       | `assets/MaskingOrchestration.java`             | `com.sap.ai.sdk:orchestration`      |
| Spring AI + Orchestration              | `assets/SpringAiOrchestration.java`            | `com.sap.ai.sdk:orchestration`      |
| Spring AI + OpenAI client              | `assets/SpringAiOpenAi.java`                   | `com.sap.ai.sdk:openai`             |
| LLM batch processing                   | `assets/BatchOrchestration.java`               | `com.sap.ai.sdk:batch` + `openai`   |
| Native OpenAI Responses API            | `assets/OpenAiNative.java`                     | `com.sap.ai.sdk:openai`             |
| RPT table completion (SAP RPT model)   | `assets/RptOrchestration.java`                 | `com.sap.ai.sdk:sap-rpt`            |

---

## Install Options

**v2 (recommended):**
```xml
<!-- Maven — orchestration only (default resource group) -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>orchestration</artifactId>
    <version>2.0.0</version>
</dependency>

<!-- Add core if using AiCoreService (custom resource groups) -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>core</artifactId>
    <version>2.0.0</version>
</dependency>
```

**v1:**
```xml
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>orchestration</artifactId>
    <version>1.22.0</version>
</dependency>

<!-- Add core if using AiCoreService (custom resource groups) -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>core</artifactId>
    <version>1.22.0</version>
</dependency>
```

```groovy
// Gradle v2
implementation 'com.sap.ai.sdk:orchestration:2.0.0'
// Add core if using AiCoreService (custom resource groups):
implementation 'com.sap.ai.sdk:core:2.0.0'
```

**v1:**
```groovy
// Gradle v1
implementation 'com.sap.ai.sdk:orchestration:1.22.0'
// Add core if using AiCoreService (custom resource groups):
implementation 'com.sap.ai.sdk:core:1.22.0'
```

Check [Maven Central](https://central.sonatype.com/artifact/com.sap.ai.sdk/orchestration) for the latest version.

---

## Quick Start

### v1 — OrchestrationPrompt

```java
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.OrchestrationPrompt;
import com.sap.ai.sdk.orchestration.OrchestrationAiModel;

// Credentials auto-loaded from AICORE_SERVICE_KEY env var or VCAP_SERVICES
var client = new OrchestrationClient();
var config = new OrchestrationModuleConfig()
    .withLlmConfig(OrchestrationAiModel.GPT_41_MINI);
var prompt = new OrchestrationPrompt("What is SAP AI Core?");
var response = client.chatCompletion(prompt, config);
System.out.println(response.getContent());
```

### v2 — PromptTemplate + fluent builder

```java
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.PromptTemplate;
import com.sap.ai.sdk.orchestration.OrchestrationAiModel;

// Credentials auto-loaded from AICORE_SERVICE_KEY env var or VCAP_SERVICES
var client = new OrchestrationClient();
var config = new OrchestrationModuleConfig(OrchestrationAiModel.GPT_41_MINI);
var prompt = PromptTemplate.create("What is SAP AI Core?");

var response = client.chatCompletion()
    .config(config)
    .promptTemplate(prompt)
    .execute();

System.out.println(response.getContent());
```

---

## Credential Setup

Set the `AICORE_SERVICE_KEY` environment variable to the JSON service key from SAP AI Core:

```bash
export AICORE_SERVICE_KEY='{"clientid":"...","clientsecret":"...","url":"...","serviceurls":{"AI_API_URL":"..."}}'
```

Or run `aicore configure` (Python CLI) to store credentials in `~/.aicore/config.json`.

See: https://sap.github.io/ai-sdk/docs/java/connecting-to-ai-core

---

## Handoffs

- **No deployment yet?** → invoke `aicore-lifecycle-management`
- **Credential/auth error?** → invoke `aicore-admin-resources`
- **Need to find a model name?** → invoke `genai-hub-foundation-models`
- **Want JS/TS code instead?** → invoke `ai-core-sdk-js`
- **Want Python code instead?** → invoke `ai-core-sdk-python`
- **Orchestration concepts without code?** → invoke `genai-hub-orchestration`
- **Migrating from v1 to v2?** → load `references/MIGRATION.md` and walk through the class/method mapping table side by side
- **SDK bug or unexpected behavior?** → https://github.com/SAP/ai-sdk-java/issues

---

## When to Load Reference Files

| Trigger                                                                                                                        | Action                                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| User is on v2 and use case matches an asset (chat, streaming, multi-turn, embeddings, grounding, prompt registry, Spring AI, filtering, masking) | Serve the matching asset from `assets/`                                                  |
| User is on v1 and any use case                                                                                                 | Use v1 sections in `references/SDK_JAVA.md`                                                         |
| Use case not covered by an asset (reasoning, structured output, Spring Boot streaming, fallback configs)                       | Use Context7 (`SAP/ai-sdk-java`) for API usage patterns if available, else `references/SDK_JAVA.md` |
| User asks to migrate from v1 to v2                                                                                             | Load `references/MIGRATION.md` — it has the full before/after mapping                              |
| Any code generation                                                                                                            | Always verify class names and method signatures against a source above                              |
