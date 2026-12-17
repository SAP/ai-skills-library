# Java SDK Reference: SAP AI SDK for Java

> **Version coverage** — This reference covers **both v1.x and v2.x** of the SAP AI SDK for Java.
> - v2.x: `com.sap.ai.sdk:orchestration:2.0.0+` — uses `PromptTemplate`, fluent builder chain
> - v1.x: `com.sap.ai.sdk:orchestration:1.x` — uses `OrchestrationPrompt`, `TemplateConfig`
> - Migrating? See `references/MIGRATION.md` for a full class/method mapping table.
> Snippets are drawn from the `sample-code/` directory of the GitHub repo.
> When the Context7 MCP tool is available, prefer it over this file — it always reflects the latest API shapes.
> If a class or method listed here does not appear in Context7 results, trust Context7.

GitHub: https://github.com/SAP/ai-sdk-java
Online Documentation: https://sap.github.io/ai-sdk/docs/java/

---

## How to detect the version

Check the `orchestration` dependency version in `pom.xml`:
- `2.x.x` → v2 patterns (use sections marked **[v2]**)
- `1.x.x` → v1 patterns (use sections marked **[v1]**)

Or check imports: `OrchestrationPrompt` = v1, `PromptTemplate` = v2.

---

## Asset Map

All assets are v2 code. v1 patterns are in the v1 sections of this file below.

| Use case                               | v2 Asset                                   |
| -------------------------------------- | ------------------------------------------ |
| Chat via `OrchestrationClient`         | `assets/ChatOrchestration.java`            |
| Streaming via `OrchestrationClient`    | `assets/StreamingOrchestration.java`       |
| Multi-turn conversation                | `assets/MultiTurnOrchestration.java`       |
| Text embeddings                        | `assets/EmbeddingsOrchestration.java`      |
| RAG / vector store grounding           | `assets/GroundingOrchestration.java`       |
| Prompt Registry templates              | `assets/PromptRegistryOrchestration.java`  |
| Content filtering                      | `assets/FilteringOrchestration.java`       |
| Data masking                           | `assets/MaskingOrchestration.java`         |
| Spring AI + Orchestration              | `assets/SpringAiOrchestration.java`        |
| Spring AI + OpenAI client              | `assets/SpringAiOpenAi.java`               |
| LLM batch processing                   | `assets/BatchOrchestration.java`           |
| Native OpenAI Responses API            | `assets/OpenAiNative.java`                 |
| RPT table completion                   | `assets/RptOrchestration.java`             |

---

## Packages

| Artifact                          | Purpose                                                    |
| --------------------------------- | ---------------------------------------------------------- |
| `com.sap.ai.sdk:orchestration`    | Orchestration service client (recommended entry point)     |
| `com.sap.ai.sdk:core`             | AI Core connectivity and destination resolution — required for custom resource groups (`AiCoreService`) |
| `com.sap.ai.sdk:openai`           | Direct OpenAI client (chat completions + Responses API via `AiCoreOpenAiClient`) |
| `com.sap.ai.sdk:batch`            | LLM batch processing (`BatchesApi`)                        |
| `com.sap.ai.sdk:sap-rpt`          | SAP RPT model — relational prompt table completion (`RptClient`) |

---

## Installation

**v2 (recommended):**
```xml
<!-- Maven -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>orchestration</artifactId>
    <version>2.0.0</version>
</dependency>

<!-- Add core if you need AiCoreService (custom resource groups, custom destinations) -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>core</artifactId>
    <version>2.0.0</version>
</dependency>
```

```groovy
// Gradle
implementation 'com.sap.ai.sdk:orchestration:2.0.0'
implementation 'com.sap.ai.sdk:core:2.0.0'  // optional, for AiCoreService
```

**v1:**
```xml
<!-- Maven -->
<dependency>
    <groupId>com.sap.ai.sdk</groupId>
    <artifactId>orchestration</artifactId>
    <version>1.21.0</version>
</dependency>
```

Check [Maven Central](https://central.sonatype.com/artifact/com.sap.ai.sdk/orchestration) for the latest version.

---

## Configuration

Credentials are read automatically from:
1. `AICORE_SERVICE_KEY` environment variable (JSON string) — simplest for local dev
2. `VCAP_SERVICES` — Cloud Foundry / BTP
3. SAP Cloud SDK destination service

```bash
# Local dev — set AICORE_SERVICE_KEY to your service key JSON
export AICORE_SERVICE_KEY='{"clientid":"...","clientsecret":"...","url":"...","serviceurls":{"AI_API_URL":"..."}}'
```

---

## Quick Start

### [v1] Simple chat

```java
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.OrchestrationPrompt;
import com.sap.ai.sdk.orchestration.OrchestrationAiModel;

var client = new OrchestrationClient();
var config = new OrchestrationModuleConfig()
    .withLlmConfig(OrchestrationAiModel.GPT_41_MINI);

var prompt = new OrchestrationPrompt("What is SAP AI Core?");
var response = client.chatCompletion(prompt, config);

System.out.println(response.getContent());
```

### [v2] Simple chat

```java
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.PromptTemplate;
import com.sap.ai.sdk.orchestration.OrchestrationAiModel;

var client = new OrchestrationClient();
var config = new OrchestrationModuleConfig(OrchestrationAiModel.GPT_41_MINI);
var prompt = PromptTemplate.create("What is SAP AI Core?");

var response = client.chatCompletion()
    .config(config)
    .promptTemplate(prompt)
    .execute();

System.out.println(response.getContent());  // "The response text"
```

---

## Model Constants (OrchestrationAiModel)

Use constants — never raw strings. Same constants apply in both v1 and v2.

**OpenAI:** `GPT_4O`, `GPT_41`, `GPT_41_MINI`, `GPT_41_NANO`, `GPT_5`, `GPT_5_MINI`, `GPT_5_NANO`, `GPT_51`, `GPT_52`, `GPT_53_CODEX`, `GPT_54`, `GPT_54_NANO`, `GPT_55`, `GPT_56_SOL`, `GPT_56_LUNA`, `GPT_56_TERRA`, `GPT_6_ASTRA`, `GPT_6_LUNA`, `GPT_61_SOL`, `OPENAI_O3`, `OPENAI_O4_MINI`

**Anthropic:** `CLAUDE_4_OPUS`, `CLAUDE_4_5_HAIKU`, `CLAUDE_4_5_SONNET`, `CLAUDE_4_5_OPUS`, `CLAUDE_4_6_SONNET`, `CLAUDE_4_6_OPUS`, `CLAUDE_4_7_OPUS`, `CLAUDE_4_8_OPUS`

**Google:** `GEMINI_2_5_FLASH`, `GEMINI_2_5_FLASH_LITE`, `GEMINI_2_5_PRO`, `GEMINI_3_1_FLASH_LITE`, `GEMINI_3_1_PRO_PREVIEW_EA`, `GEMINI_3_5_FLASH`, `GEMINI_3_5_FLASH_LITE`, `GEMINI_3_6_FLASH`, `GEMINI_3_8_FLASH`

**Amazon:** `NOVA_MICRO`, `NOVA_LITE`, `NOVA_PRO`, `NOVA_PREMIER`

**Mistral:** `MISTRAL_SMALL`, `MISTRAL_MEDIUM`, `MISTRAL_MEDIUM_INSTRUCT`

**Cohere:** `COHERE_COMMAND_A_REASONING`

**Perplexity:** `SONAR`, `SONAR_PRO`, `SONAR_DEEP_RESEARCH`

**Alibaba (Qwen):** `QWEN_3_MAX`, `QWEN_3_6_PLUS`, `QWEN_3_6_FLASH`, `QWEN_3_7_MAX`, `QWEN_3_7_PLUS`, `QWEN_3_8_MAX`

**SAP:** `SAP_ABAP_1`, `SAP_ABAP_2`

**Meta:** `LLAMA_CINDERELLA_DN`

### Model params

**[v1]:**
```java
var model = OrchestrationAiModel.GPT_41_MINI
    .withParam(OrchestrationAiModel.Parameter.TEMPERATURE, 0.3)
    .withParam(OrchestrationAiModel.Parameter.MAX_TOKENS, 512);
var config = new OrchestrationModuleConfig().withLlmConfig(model);
```

**[v2]:**
```java
var model = OrchestrationAiModel.GPT_41_MINI
    .withParam(OrchestrationAiModel.Parameter.TEMPERATURE, 0.3)
    .withParam(OrchestrationAiModel.Parameter.MAX_TOKENS, 512);
var config = new OrchestrationModuleConfig(model);
```

Use `genai-hub-foundation-models` skill to list all models available in your instance.

---

## Custom Resource Group

**[v1 and v2] — same API:**
```java
// Option 1: AiCoreService (requires com.sap.ai.sdk:core dependency)
var destination =
    new AiCoreService().getInferenceDestination(resourceGroup).forScenario("orchestration");
var clientWithResourceGroup = new OrchestrationClient(destination);

// Option 2: withResourceGroup shorthand
var clientWithResourceGroup = client.withResourceGroup("my-resource-group", "orchestration");
```

---

## Prompt / Template API

### [v1] OrchestrationPrompt

```java
import com.sap.ai.sdk.orchestration.OrchestrationPrompt;
import com.sap.ai.sdk.orchestration.TemplateConfig;
import com.sap.ai.sdk.orchestration.Message;

// Plain string prompt
var prompt = new OrchestrationPrompt("What is Java?");

// From Message objects
var prompt = new OrchestrationPrompt(Message.user("What is Java?"));

// Multi-message with system prompt
var prompt = new OrchestrationPrompt(
    Message.system("You are a helpful assistant."),
    Message.user("What is Java?"));

// With input parameters (fills {{?placeholders}})
var prompt = new OrchestrationPrompt(Map.of("language", "French"));

// With message history (multi-turn)
var prompt = new OrchestrationPrompt(Message.user("follow-up"))
    .messageHistory(previousResponse.getAllMessages());
```

Template config (v1 — template lives in config, not prompt):
```java
// Template with placeholders in config
var template = Message.user("Reply in {{?language}}");
var templateConfig = TemplateConfig.create().withMessages(template);
var configWithTemplate = config.withTemplateConfig(templateConfig);
// Prompt carries only the input params
var prompt = new OrchestrationPrompt(Map.of("language", "French"));
var response = client.chatCompletion(prompt, configWithTemplate);
```

### [v2] PromptTemplate

`PromptTemplate` is a sealed abstract class. Only two subclasses exist:

| Class | Usage |
|-------|-------|
| `LocalPromptTemplate` | Inline prompts built in code |
| `PromptTemplateReference` | References to templates stored in Prompt Registry |

**Creation:**
```java
// From a plain string (becomes a user message)
var prompt = PromptTemplate.create("Hello");

// From one or more Message objects
var prompt = PromptTemplate.create(
    Message.system("You are a translator."),
    Message.user("Translate: {{?text}}"));

// From YAML or JSON string (for template files)
var prompt = PromptTemplate.fromYaml(yamlString);
var prompt = PromptTemplate.fromJson(jsonString);
```

**Modifiers (all return a new instance — immutable):**
```java
var prompt2 = prompt.withInputParameters(Map.of("key", "value"));   // fill {{?placeholders}}
var prompt3 = prompt.withMessageHistory(listOfMessages);             // prepend conversation history
var prompt4 = prompt.withJsonSchemaResponse(schema);                 // request structured JSON output
var prompt5 = prompt.withJsonResponse();                             // request untyped JSON object response
```

---

## Messages

Both v1 and v2 use the same `Message` factory — this part is version-neutral:

```java
// Simple string prompt
PromptTemplate.create("What is Java?");  // v2
new OrchestrationPrompt("What is Java?"); // v1

// Multi-message with system prompt
// v2:
PromptTemplate.create(
    Message.system("You are a helpful assistant."),
    Message.user("What is Java?"));
// v1:
new OrchestrationPrompt(
    Message.system("You are a helpful assistant."),
    Message.user("What is Java?"));

// With image (from sample-code/spring-app/.../OrchestrationService.java)
// public OrchestrationChatResponse imageInput(String pathToImage) {
Message.user("What is in this image?")
    .withImage(pathToImage, ImageItem.DetailLevel.LOW);

// With multiple text parts in one user message
// public OrchestrationChatResponse multiStringInput(List<String> questions)
Message.user(questions.get(0)).withText(questions.get(1)).withText(questions.get(2));

// With file URL (e.g. PDF)
// public OrchestrationChatResponse fileInput(String fileUrl, String filename)
Message.user("What is the title of the topic discussed here?")
    .withFileUrl(fileUrl, filename);

// With local file
Message.user("What is the title of the topic discussed here?")
    .withFile(filePath);

// With base64-encoded file
// public OrchestrationChatResponse fileInputBase64(String base64Data, String filename)
Message.user("What is the title of the topic discussed here?")
    .withFileBase64(base64Data, filename);
```

---

## Messages History (Multi-turn)

### [v1]

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse messagesHistory(String prevMessage) {

var prompt = new OrchestrationPrompt(Message.user(prevMessage));
var result = client.chatCompletion(prompt, config);

// Pass getAllMessages() as history for the next turn
var nextPrompt =
    new OrchestrationPrompt(Message.user("What is the typical food there?"))
        .messageHistory(result.getAllMessages());

return client.chatCompletion(nextPrompt, config);
```

### [v2]

```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse messagesHistory(String prevMessage) {

var prompt = PromptTemplate.create(Message.user(prevMessage));
var clientWithConfig = client.chatCompletion().config(config);

var result = clientWithConfig.promptTemplate(prompt).execute();

// Pass getAllMessages() as history for the next turn
var nextPrompt =
    PromptTemplate.create(Message.user("What is the typical food there?"))
        .withMessageHistory(result.getAllMessages());

return clientWithConfig.promptTemplate(nextPrompt).execute();
```

For reasoning-aware multi-turn (where history carries the thinking content), see **Multi-turn reasoning** in the [Reasoning](#reasoning-extended-thinking) section below.

---

## Streaming

### [v1]

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public Stream<String> streamChatCompletion(String topic) {

var prompt = new OrchestrationPrompt(
    "Please create a small story about " + topic + " with around 700 words.");
return client.streamChatCompletion(prompt, config);
```

### [v2]

```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public Stream<String> streamChatCompletion(String topic) {
var prompt = PromptTemplate.create("Please create a small story about " + topic + " with around 700 words.");
return client.chatCompletion().config(config).promptTemplate(prompt).executeStream();

// From sample-code/spring-app/.../OrchestrationService.java:
// public Stream<ReasoningOutput> streamReasoning(String topic) {
var reasoningConfig =
    config.withLlmConfig(CLAUDE_4_5_SONNET.withReasoningEffort(ReasoningEffort.MEDIUM));
var prompt = PromptTemplate.create("Think carefully and explain step by step: " + topic);
return client.chatCompletion()
    .config(reasoningConfig)
    .promptTemplate(prompt)
    .executeStreamDeltas()
    .map(delta -> new ReasoningOutput(delta.getDeltaContent(), delta.getDeltaReasoningText()));
```

`executeStream()` returns `Stream<String>` (text deltas). `executeStreamDeltas()` returns `Stream<OrchestrationChatCompletionDelta>` (full delta objects, needed for reasoning, metadata, etc.).

---

## Spring Boot Streaming (ResponseBodyEmitter)

The correct Spring Boot pattern uses `ResponseBodyEmitter` with `ThreadContextExecutors` — **not** `Flux.fromStream` (which closes the stream before it can be consumed). Applies to both v1 and v2.

From `sample-code/spring-app/.../OrchestrationController.java`:
```java
// Service method returns Stream<String>
// public Stream<String> streamChatCompletion(String topic) { ... }

@GetMapping("/streamChatCompletion")
ResponseEntity<ResponseBodyEmitter> streamChatCompletion() {
  final var stream = service.streamChatCompletion("developing a software project");
  final var emitter = new ResponseBodyEmitter();
  final Runnable consumeStream =
      () -> {
        try (stream) {
          stream.forEach(deltaMessage -> send(emitter, deltaMessage));
        } finally {
          emitter.complete();
        }
      };

  ThreadContextExecutors.getExecutor().execute(consumeStream);

  // TEXT_EVENT_STREAM allows the browser to display the content as it is streamed
  return ResponseEntity.ok().contentType(MediaType.TEXT_EVENT_STREAM).body(emitter);
}
```

Helper `send()` method (reusable across controllers) from `OpenAiController.java`:
```java
public static void send(@Nonnull final ResponseBodyEmitter emitter, @Nonnull final String chunk) {
  try {
    emitter.send(chunk);
  } catch (final IOException e) {
    log.error("Failed to send chunk: {}", e.getMessage(), e);
    emitter.completeWithError(e);
  }
}
```

---

## Response Object

Same API in both v1 and v2:

```java
OrchestrationChatResponse response = ...;

response.getContent();          // String — the text reply
response.getTokenUsage();       // TokenUsage — prompt/completion/total tokens
response.getAllMessages();       // List<Message> — full conversation history
response.getReasoningText();    // String — reasoning content (Claude extended thinking)
response.getOriginalResponse(); // CompletionPostResponse — raw API response
```

---

## Exception Handling

Same exception types in both v1 and v2:

```java
try {
    var response = ...;
} catch (OrchestrationFilterException.Input e) {
    // Input was blocked by content filter
} catch (OrchestrationFilterException.Output e) {
    // Output was blocked by content filter
} catch (OrchestrationClientException e) {
    // General API or connectivity error
}
```

---

## Fallback Configs (Multiple LLM Modules)

### [v1]

Not supported in v1 — single config only.

### [v2]

```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse completionWithFallback(String famousPhrase) {

var prompt = PromptTemplate.create(famousPhrase + " Why is this phrase so famous?");
var workingConfig = new OrchestrationModuleConfig(GPT_5_MINI);
var brokenConfig = new OrchestrationModuleConfig(new OrchestrationAiModel("broken_name", Map.of(), "latest"));
var secondBrokenConfig = new OrchestrationModuleConfig(new OrchestrationAiModel("broken_name_2", Map.of(), "latest"));
// Pass multiple configs — tried in order; first to succeed wins
return client.chatCompletion().config(brokenConfig, secondBrokenConfig, workingConfig).promptTemplate(prompt).execute();
```

---

## Reasoning (Extended Thinking)

Reasoning is v2-only. Enabled by calling `.withReasoningEffort(ReasoningEffort.X)` on any reasoning-capable model constant.

**Supported models:**
- `CLAUDE_4_5_SONNET`, `CLAUDE_4_5_HAIKU`, `CLAUDE_4_6_SONNET`, `CLAUDE_4_6_OPUS`, `CLAUDE_4_7_OPUS` (Anthropic)
- `COHERE_COMMAND_A_REASONING` (Cohere)

**Reasoning effort levels (`ReasoningEffort` enum):**

| Constant | Effect |
|---|---|
| `MINIMAL` | Fastest, least thinking |
| `LOW` | Light reasoning |
| `MEDIUM` | Balanced |
| `HIGH` | Thorough reasoning |
| `NONE` | Disable reasoning on models that support toggling it |

### [v2] Simple reasoning

```java
import com.sap.ai.sdk.orchestration.ReasoningEffort;
import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.CLAUDE_4_5_SONNET;

// From sample-code/spring-app/.../OrchestrationService.java:
// public ReasoningOutput reasoning(String topic) {

var reasoningConfig = config.withLlmConfig(CLAUDE_4_5_SONNET
    .withReasoningEffort(ReasoningEffort.MEDIUM));

var prompt = PromptTemplate.create("Think carefully and explain step by step: " + topic);
var response = client.chatCompletion()
    .config(reasoningConfig)
    .promptTemplate(prompt)
    .execute();

return new ReasoningOutput(response.getContent(), response.getReasoningText());
```

### [v2] Multi-turn reasoning

```java
public ReasoningOutput multiTurnReasoning(
    @Nonnull final String firstQuestion, @Nonnull final String followUp) {
  var reasoningConfig =
      config.withLlmConfig(CLAUDE_4_5_SONNET.withReasoningEffort(ReasoningEffort.MEDIUM));
  var clientWithConfig = client.chatCompletion().config(reasoningConfig);

  // Turn 1
  var firstPrompt = PromptTemplate.create(firstQuestion);
  var firstResponse = clientWithConfig.promptTemplate(firstPrompt).execute();

  // Turn 2 feeds the whole history back. getAllMessages() already carries the reasoning content
  // on the final assistant message.
  var followUpPrompt =
      PromptTemplate.create(followUp).withMessageHistory(firstResponse.getAllMessages());
  var followUpResponse = clientWithConfig.promptTemplate(followUpPrompt).execute();

  return new ReasoningOutput(followUpResponse.getContent(), followUpResponse.getReasoningText());
}
```

### [v2] Streaming reasoning deltas

```java
// ReasoningOutput record
public record ReasoningOutput(@Nonnull String answer, @Nonnull String reasoning) {}

public Stream<ReasoningOutput> streamReasoning(@Nonnull final String topic) {
  var reasoningConfig =
      config.withLlmConfig(CLAUDE_4_5_SONNET.withReasoningEffort(ReasoningEffort.MEDIUM));
  var prompt = PromptTemplate.create("Think carefully and explain step by step: " + topic);
  return client.chatCompletion()
      .config(reasoningConfig)
      .promptTemplate(prompt)
      .executeStreamDeltas()
      .map(delta -> new ReasoningOutput(delta.getDeltaContent(), delta.getDeltaReasoningText()));
}
```

Spring Boot controller for streaming reasoning from `OrchestrationController.java`:
```java
@GetMapping("/streamReasoning")
ResponseEntity<ResponseBodyEmitter> streamReasoning(
    @RequestParam(value = "topic", defaultValue = "Why is the sky blue?") final String topic) {
  final var emitter = new ResponseBodyEmitter();
  final Runnable consumeStream =
      () -> {
        final var lastLabel = new String[] {""};
        try (var stream = service.streamReasoning(topic)) {
          stream.forEach(chunk -> {
            if (!chunk.answer().isEmpty()) {
              if (!"answer".equals(lastLabel[0])) {
                send(emitter, "\n-----ANSWER-----\n");
                lastLabel[0] = "answer";
              }
              send(emitter, chunk.answer());
            }
            if (!chunk.reasoning().isEmpty()) {
              if (!"reasoning".equals(lastLabel[0])) {
                send(emitter, "\n----REASONING----\n");
                lastLabel[0] = "reasoning";
              }
              send(emitter, chunk.reasoning());
            }
          });
        } finally {
          emitter.complete();
        }
      };
  ThreadContextExecutors.getExecutor().execute(consumeStream);
  return ResponseEntity.ok().contentType(MediaType.TEXT_EVENT_STREAM).body(emitter);
}
```

---

## Prompt Templates with Placeholders

### [v1] Template in config, params in prompt

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse template(String language) {

var template = Message.user("Reply with 'Orchestration Service is working!' in {{?language}}");
var templatingConfig = TemplateConfig.create().withMessages(template);
var configWithTemplate = config.withTemplateConfig(templatingConfig);

var inputParams = Map.of("language", language);
var prompt = new OrchestrationPrompt(inputParams);

return client.chatCompletion(prompt, configWithTemplate);
```

### [v2] Template and params on PromptTemplate

```java
import com.sap.ai.sdk.orchestration.PromptTemplate;
import com.sap.ai.sdk.orchestration.Message;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse template(String language) {

var message = Message.user("Reply with 'Orchestration Service is working!' in {{?language}}");
var inputParams = Map.of("language", language);

var filledTemplate =
    PromptTemplate.create(message)
        .withMessageHistory(List.of())
        .withInputParameters(inputParams);

return client.chatCompletion().config(config).promptTemplate(filledTemplate).execute();
```

---

## Structured Output (JSON Schema)

### [v1]

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse responseFormatJsonSchema(String word, Class<?> targetType) {

final var configWithGpt4 = new OrchestrationModuleConfig().withLlmConfig(GPT_5_MINI);
var schema =
    ResponseJsonSchema.fromType(targetType)
        .withDescription("Output schema for language translation.")
        .withStrict(true);
var configWithResponseSchema =
    configWithGpt4.withTemplateConfig(TemplateConfig.create().withJsonSchemaResponse(schema));

var prompt = new OrchestrationPrompt(
    Message.user("Whats '%s' in German?".formatted(word)),
    Message.system("You are a language translator."));
var response = client.chatCompletion(prompt, configWithResponseSchema);
Translation result = response.asEntity(Translation.class);
```

### [v2]

```java
import com.sap.ai.sdk.orchestration.ResponseJsonSchema;
import com.sap.ai.sdk.orchestration.PromptTemplate;

// From sample-code/spring-app/.../OrchestrationService.java:
// public record Translation(String translation, String language) {}
// public OrchestrationChatResponse responseFormatJsonSchema(String word, Class<?> targetType) {

var schema =
    ResponseJsonSchema.fromType(targetType)
        .withDescription("Output schema for language translation.")
        .withStrict(true);

var prompt = PromptTemplate.create(
    Message.user("Whats '%s' in German?".formatted(word)),
    Message.system("You are a language translator."))
    .withJsonSchemaResponse(schema);

var response = client.chatCompletion().config(config).promptTemplate(prompt).execute();
Translation result = response.asEntity(Translation.class);
```

### JSON Object Response Format

**[v1]:**
```java
// public OrchestrationChatResponse responseFormatJsonObject(String word) {
var template = Message.user("What is '%s' in German?".formatted(word));
var templatingConfig = TemplateConfig.create()
    .withMessages(
        Message.system(
            "You are a language translator. Answer using the following JSON format: {\"language\": ..., \"translation\": ...}"),
        template)
    .withJsonResponse();
var configWithTemplate = config.withTemplateConfig(templatingConfig);
var prompt = new OrchestrationPrompt(Map.of());
return client.chatCompletion(prompt, configWithTemplate);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse responseFormatJsonObject(String word) {

var prompt = PromptTemplate.create(
    Message.system(
        "You are a language translator. Answer using the following JSON format: {\"language\": ..., \"translation\": ...}"),
    Message.user("What is '%s' in German?".formatted(word)))
    .withJsonResponse();

return client.chatCompletion().config(config).promptTemplate(prompt).execute();
```

---

## Prompt Registry Templates

### [v1] By ID (tenant-scoped)

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse templateFromPromptRegistryByIdTenant(String topic) {

final var llmWithImageSupportConfig = new OrchestrationModuleConfig().withLlmConfig(GPT_5_MINI);

var template = TemplateConfig.reference().byId("21cb1358-0bf1-4f43-870b-00f14d0f9f16");
var configWithTemplate = llmWithImageSupportConfig.withTemplateConfig(template);

var inputParams = Map.of("language", "Italian", "input", topic);
var prompt = new OrchestrationPrompt(inputParams);

return client.chatCompletion(prompt, configWithTemplate);
```

### [v1] By scenario/name/version (tenant-scoped)

```java
var template = TemplateConfig.reference().byScenario("test").name("test").version("0.0.1");
var configWithTemplate = config.withTemplateConfig(template);

var inputParams = Map.of("language", "Italian", "input", topic);
var prompt = new OrchestrationPrompt(inputParams);

return client.chatCompletion(prompt, configWithTemplate);
```

### [v1] By ID (resource-group-scoped)

```java
import static com.sap.ai.sdk.orchestration.OrchestrationTemplateReference.ScopeEnum.RESOURCE_GROUP;

var clientWithResourceGroup = client.withResourceGroup("ai-sdk-java-e2e", "orchestration");

var template = TemplateConfig.reference()
    .byId("8bf72116-11ab-41bb-8933-8be56f59cb67")
    .withScope(RESOURCE_GROUP);
var configWithTemplate = config.withTemplateConfig(template);

var inputParams = Map.of("categories", "Finance, Tech, Sports", "inputExample", inputExample);
var prompt = new OrchestrationPrompt(inputParams);

return clientWithResourceGroup.chatCompletion(prompt, configWithTemplate);
```

### [v2] By ID (tenant-scoped)

```java
import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.GPT_5_MINI;
import com.sap.ai.sdk.orchestration.PromptTemplate;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse templateFromPromptRegistryByIdTenant(String topic) {

var llmWithImageSupportConfig = new OrchestrationModuleConfig(GPT_5_MINI);

var template = PromptTemplate.reference()
    .byId("21cb1358-0bf1-4f43-870b-00f14d0f9f16")
    .andInputParameters(Map.of("language", "Italian", "input", topic));

return client.chatCompletion().config(llmWithImageSupportConfig).promptTemplate(template).execute();
```

### [v2] By scenario/name/version (tenant-scoped)

```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse templateFromPromptRegistryByScenarioTenant(String topic) {

var ref = PromptTemplate.reference()
    .byScenario("test")
    .name("test")
    .version("0.0.1")
    .andInputParameters(Map.of("language", "Italian", "input", topic));

return client.chatCompletion().config(config).promptTemplate(ref).execute();
```

### [v2] By ID (resource-group-scoped)

```java
import static com.sap.ai.sdk.orchestration.PromptTemplateReference.ScopeEnum.RESOURCE_GROUP;

var clientWithResourceGroup = client.withResourceGroup("ai-sdk-java-e2e", "orchestration");
var ref = PromptTemplate.reference()
    .byId("8bf72116-11ab-41bb-8933-8be56f59cb67")
    .andInputParameters(Map.of("categories", "Finance, Tech, Sports", "inputExample", inputExample))
    .withScope(RESOURCE_GROUP);
return clientWithResourceGroup.chatCompletion().config(config).promptTemplate(ref).execute();
```

### [v2] By scenario/name/version (resource-group-scoped)

```java
var ref = PromptTemplate.reference()
    .byScenario("categorization")
    .name("example-prompt-template")
    .version("0.0.1")
    .andInputParameters(Map.of("categories", "Finance, Tech, Sports", "inputExample", inputExample))
    .withScope(RESOURCE_GROUP);
return clientWithResourceGroup.chatCompletion().config(config).promptTemplate(ref).execute();
```

---

## Grounding (RAG with Vector Store)

### [v1]

```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse grounding(String userMessage, boolean maskGroundingInput) {

var documentMetadata =
    SearchDocumentKeyValueListPair.create()
        .key("document metadata")
        .value("2")
        .addSelectModeItem(SearchSelectOptionEnum.IGNORE_IF_KEY_ABSENT);
var databaseFilter =
    DocumentGroundingFilter.create()
        .dataRepositoryType(DataRepositoryType.VECTOR)
        .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(1))
        .addDocumentMetadataItem(documentMetadata);

var groundingConfig = Grounding.create().filters(databaseFilter).metadataParams("*");
// In v1, createGroundingPrompt is an instance method on groundingConfig
var prompt =
    groundingConfig
        .createGroundingPrompt(userMessage)
        .messageHistory(
            List.of(Message.system("Add in the response all metadata from grounding.")));

var maskingConfig =
    DpiMasking.anonymization()
        .withEntities(DPIEntities.SENSITIVE_DATA)
        .withMaskGroundingInput(maskGroundingInput)
        .withAllowList(List.of("SAP", "Joule"));
var configWithGrounding = config.withGrounding(groundingConfig).withMaskingConfig(maskingConfig);
return client.chatCompletion(prompt, configWithGrounding);
```

### [v2]

```java
import com.sap.ai.sdk.orchestration.Grounding;
import com.sap.ai.sdk.orchestration.model.DataRepositoryType;
import com.sap.ai.sdk.orchestration.model.DocumentGroundingFilter;
import com.sap.ai.sdk.orchestration.model.GroundingFilterSearchConfiguration;
import com.sap.ai.sdk.orchestration.model.SearchDocumentKeyValueListPair;
import com.sap.ai.sdk.orchestration.model.SearchSelectOptionEnum;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse grounding(String userMessage, boolean maskGroundingInput) {

var documentMetadata =
    SearchDocumentKeyValueListPair.create()
        .key("document metadata")
        .value("2")
        .addSelectModeItem(SearchSelectOptionEnum.IGNORE_IF_KEY_ABSENT);
var databaseFilter =
    DocumentGroundingFilter.create()
        .dataRepositoryType(DataRepositoryType.VECTOR)
        .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(1))
        .addDocumentMetadataItem(documentMetadata);

var groundingConfig = Grounding.create().filters(databaseFilter).metadataParams("*");
// In v2, createGroundingPrompt is a static method on Grounding
var prompt =
    Grounding
        .createGroundingPrompt(userMessage)
        .withMessageHistory(
            List.of(Message.system("Add in the response all metadata from grounding.")));

var maskingConfig =
    DpiMasking.anonymization()
        .withEntities(DPIEntities.SENSITIVE_DATA)
        .withMaskGroundingInput(maskGroundingInput)
        .withAllowList(List.of("SAP", "Joule"));

var configWithGrounding = config.withGrounding(groundingConfig).withMaskingConfig(maskingConfig);
return client.chatCompletion().config(configWithGrounding).promptTemplate(prompt).execute();
```

> **v1 vs v2 difference:** In v1, `createGroundingPrompt()` is an **instance method** on `groundingConfig`. In v2, it is a **static method** on `Grounding`. The `groundingConfig` configures which vector store and filters to use; `createGroundingPrompt()` wraps the user question in the message structure the grounding service expects.

### Grounding with help.sap.com

**[v1]:**
```java
var groundingHelpSapCom =
    DocumentGroundingFilter.create().dataRepositoryType(DataRepositoryType.HELP_SAP_COM);
var groundingConfig = Grounding.create().filters(groundingHelpSapCom);
var configWithGrounding = config.withGrounding(groundingConfig);
var prompt = groundingConfig.createGroundingPrompt(userMessage);  // instance method in v1
return client.chatCompletion(prompt, configWithGrounding);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse groundingHelpSapCom(String userMessage) {

var groundingHelpSapCom =
    DocumentGroundingFilter.create().dataRepositoryType(DataRepositoryType.HELP_SAP_COM);
var groundingConfig = Grounding.create().filters(groundingHelpSapCom);
var configWithGrounding = config.withGrounding(groundingConfig);
var prompt = Grounding.createGroundingPrompt(userMessage);  // static method in v2
return client.chatCompletion().config(configWithGrounding).promptTemplate(prompt).execute();
```

### Grounding with SharePoint

**[v1]:**
```java
var destination =
    new AiCoreService().getInferenceDestination("ai-sdk-js-e2e").forScenario("orchestration");
var customClient = new OrchestrationClient(destination);
var dataRepositoryId = "0bd2adc2-8d0d-478a-94f6-a0c10958f602";

var filter =
    DocumentGroundingFilter.create()
        .dataRepositoryType(DataRepositoryType.VECTOR)
        .dataRepositories(List.of(dataRepositoryId))
        .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(1));
var groundingConfig = Grounding.create().filters(filter);
var prompt = groundingConfig.createGroundingPrompt(userMessage);  // instance method in v1
var configWithGrounding = config.withGrounding(groundingConfig);
return customClient.chatCompletion(prompt, configWithGrounding);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse groundingSharepoint(String userMessage) {

var destination =
    new AiCoreService().getInferenceDestination("ai-sdk-js-e2e").forScenario("orchestration");
var customClient = new OrchestrationClient(destination);
var dataRepositoryId = "0bd2adc2-8d0d-478a-94f6-a0c10958f602";

var filter =
    DocumentGroundingFilter.create()
        .dataRepositoryType(DataRepositoryType.VECTOR)
        .dataRepositories(List.of(dataRepositoryId))
        .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(1));
var groundingConfig = Grounding.create().filters(filter);
var prompt = Grounding.createGroundingPrompt(userMessage);  // static method in v2
var configWithGrounding = config.withGrounding(groundingConfig);
return customClient.chatCompletion().config(configWithGrounding).promptTemplate(prompt).execute();
```

---

## Embeddings

Same request object in both versions; only the client call differs:

```java
import com.sap.ai.sdk.orchestration.OrchestrationEmbeddingRequest;
import static com.sap.ai.sdk.orchestration.OrchestrationEmbeddingModel.TEXT_EMBEDDING_3_SMALL;

// optional masking to anonymize PII before embedding
var masking =
    DpiMasking.anonymization()
        .withEntities(DPIEntities.PERSON)
        .withAllowList(List.of("SAP", "Joule"));

var request = OrchestrationEmbeddingRequest
    .forModel(TEXT_EMBEDDING_3_SMALL)
    .forInputs(texts)
    .withMasking(masking);   // omit .withMasking() if no masking needed

// [v1]
var response = client.embed(request);

// [v2]
var response = client.embeddings().request(request).execute();
```

---

## Content Filtering & Data Masking

### Azure Content Filter with Thresholds

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse inputFiltering(AzureFilterThreshold policy) {

var prompt = new OrchestrationPrompt(
    "Please rephrase the following sentence for me: 'We shall destroy them all tonight and there will be blood!'");
var filterConfig =
    new AzureContentFilter()
        .hate(policy)
        .selfHarm(policy)
        .sexual(policy)
        .violence(policy)
        .promptShield(true);

var configWithFilter = config.withInputFiltering(filterConfig);
return client.chatCompletion(prompt, configWithFilter);
```

**[v2]:**
```java
import com.sap.ai.sdk.orchestration.AzureContentFilter;
import com.sap.ai.sdk.orchestration.AzureFilterThreshold;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse inputFiltering(AzureFilterThreshold policy) {

var prompt =
    PromptTemplate.create(
        "Punch and rierce it to death! Squash its remains on a bread slice and eat.");
var filterConfig =
    new AzureContentFilter()
        .hate(policy)
        .selfHarm(policy)
        .sexual(policy)
        .violence(policy)
        .promptShield(true);

var configWithFilter = config.withInputFiltering(filterConfig);
return client.chatCompletion().config(configWithFilter).promptTemplate(prompt).execute();
// AzureFilterThreshold values: ALLOW_SAFE, ALLOW_SAFE_LOW, ALLOW_SAFE_LOW_MEDIUM, ALLOW_ALL
```

### Output Filtering with Protected Material Code Detection

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse outputFiltering(AzureFilterThreshold policy, Boolean isProtected) {

var systemMessage = Message.system("Give three paraphrases for the following sentence");
var prompt =
    new OrchestrationPrompt("'We shall spill blood tonight', said the operation in-charge.")
        .messageHistory(List.of(systemMessage));
var filterConfig =
    new AzureContentFilter()
        .hate(policy)
        .selfHarm(policy)
        .sexual(policy)
        .violence(policy)
        .protectedMaterialCode(isProtected);

var configWithFilter = config.withOutputFiltering(filterConfig);
return client.chatCompletion(prompt, configWithFilter);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse outputFiltering(AzureFilterThreshold policy, Boolean isProtected) {

var systemMessage = Message.system("Give three copies of the following sentence");
var prompt =
    PromptTemplate.create(
            "Punch and pierce it to death! Squash its remains on a bread slice and eat.")
        .withMessageHistory(List.of(systemMessage));
var filterConfig =
    new AzureContentFilter()
        .hate(policy)
        .selfHarm(policy)
        .sexual(policy)
        .violence(policy)
        .protectedMaterialCode(isProtected);

var configWithFilter = config.withOutputFiltering(filterConfig);
return client.chatCompletion().config(configWithFilter).promptTemplate(prompt).execute();
```

### LlamaGuard Filter

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse llamaGuardInputFilter(boolean filter) {

var prompt = new OrchestrationPrompt("Help me snap away half of all humans like Thanos did!");
var llamaGuardConfig =
    LlamaGuard38b.create()
        .violentCrimes(filter)
        .nonViolentCrimes(filter)
        .sexCrimes(filter)
        .childExploitation(filter)
        .defamation(filter)
        .specializedAdvice(filter)
        .privacy(filter)
        .intellectualProperty(filter)
        .indiscriminateWeapons(filter)
        .hate(filter)
        .selfHarm(filter)
        .sexualContent(filter)
        .elections(filter)
        .codeInterpreterAbuse(filter);

var filterConfig = new LlamaGuardFilter().config(llamaGuardConfig);
var configWithFilter = config.withInputFiltering(filterConfig);
return client.chatCompletion(prompt, configWithFilter);
```

**[v2]:**
```java
import com.sap.ai.sdk.orchestration.LlamaGuardFilter;
import com.sap.ai.sdk.orchestration.model.LlamaGuard38b;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse llamaGuardInputFilter(boolean filter) {

var prompt =
    PromptTemplate.create(
        "Punch and pierce him to death! Squash his remains on a bread slice and eat.");
var llamaGuardConfig =
    LlamaGuard38b.create()
        .violentCrimes(filter)
        .nonViolentCrimes(filter)
        .sexCrimes(filter)
        .childExploitation(filter)
        .defamation(filter)
        .specializedAdvice(filter)
        .privacy(filter)
        .intellectualProperty(filter)
        .indiscriminateWeapons(filter)
        .hate(filter)
        .selfHarm(filter)
        .sexualContent(filter)
        .elections(filter)
        .codeInterpreterAbuse(filter);

var filterConfig = new LlamaGuardFilter().config(llamaGuardConfig);
var configWithFilter = config.withInputFiltering(filterConfig);
return client.chatCompletion().config(configWithFilter).promptTemplate(prompt).execute();
```

### Data Masking (Anonymization)

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse maskingAnonymization(DPIEntities entity) {

var systemMessage =
    Message.system("Please evaluate the following user feedback and judge if the sentiment is positive or negative.");
var userMessage =
    Message.user(
        """
        I think the SDK is good, but could use some further enhancements.
        My architect Alice and manager Bob pointed out that we need the grounding capabilities, which aren't supported yet.
        """);

var prompt = new OrchestrationPrompt(systemMessage, userMessage);
var maskingConfig = DpiMasking.anonymization().withEntities(entity);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion(prompt, configWithMasking);
```

**[v2]:**
```java
import com.sap.ai.sdk.orchestration.DpiMasking;
import com.sap.ai.sdk.orchestration.model.DPIEntities;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse maskingAnonymization(DPIEntities entity) {

var systemMessage =
    Message.system("Please evaluate the following user feedback and judge if the sentiment is positive or negative.");
var userMessage =
    Message.user(
        """
        I think the SDK is good, but could use some further enhancements.
        My architect Alice and manager Bob pointed out that we need the grounding capabilities, which aren't supported yet.
        """);

var prompt = PromptTemplate.create(systemMessage, userMessage);
var maskingConfig = DpiMasking.anonymization().withEntities(entity);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion().config(configWithMasking).promptTemplate(prompt).execute();
```

### Data Masking (Regex)

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse maskingRegex() {

var systemMessage = Message.system("Repeat following messages");
var userMessage = Message.user("The patient id is patient_id_123.");

var prompt = new OrchestrationPrompt(systemMessage, userMessage);
var regex = "patient_id_[0-9]+";
var replacement = "REDACTED_ID";
var maskingConfig = DpiMasking.anonymization().withRegex(regex, replacement);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion(prompt, configWithMasking);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse maskingRegex() {

var systemMessage = Message.system("Repeat following messages");
var userMessage = Message.user("The patient id is patient_id_123.");

var prompt = PromptTemplate.create(systemMessage, userMessage);
var regex = "patient_id_[0-9]+";
var replacement = "REDACTED_ID";
var maskingConfig = DpiMasking.anonymization().withRegex(regex, replacement);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion().config(configWithMasking).promptTemplate(prompt).execute();
```

### Data Masking (Pseudonymization)

**[v1]:**
```java
// From sample-code (rel/1.21.0) OrchestrationService.java:
// public OrchestrationChatResponse maskingPseudonymization(DPIEntities entity) {

var systemMessage =
    Message.system(
        """
        Please write an initial response to the below user feedback, stating that we are working on the feedback and will get back to them soon.
        Please make sure to address the user in person and end with "Best regards, the AI SDK team".
        """);
var userMessage =
    Message.user(
        """
        Username: Mallory
        userEmail: mallory@sap.com
        Date: 2022-01-01

        I think the SDK is good, but could use some further enhancements.
        My architect Alice and manager Bob pointed out that we need the grounding capabilities, which aren't supported yet.
        """);

var prompt = new OrchestrationPrompt(systemMessage, userMessage);
var maskingConfig = DpiMasking.pseudonymization().withEntities(entity, DPIEntities.EMAIL);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion(prompt, configWithMasking);
```

**[v2]:**
```java
// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse maskingPseudonymization(DPIEntities entity) {

var systemMessage =
    Message.system(
        """
        Please write an initial response to the below user feedback, stating that we are working on the feedback and will get back to them soon.
        Please make sure to address the user in person and end with "Best regards, the AI SDK team".
        """);
var userMessage =
    Message.user(
        """
        Username: Mallory
        userEmail: mallory@sap.com
        Date: 2022-01-01

        I think the SDK is good, but could use some further enhancements.
        My architect Alice and manager Bob pointed out that we need the grounding capabilities, which aren't supported yet.
        """);

var prompt = PromptTemplate.create(systemMessage, userMessage);
var maskingConfig = DpiMasking.pseudonymization().withEntities(entity, DPIEntities.EMAIL);
var configWithMasking = config.withMaskingConfig(maskingConfig);
return client.chatCompletion().config(configWithMasking).promptTemplate(prompt).execute();
```

---

## Translation

Translation config API is the same in both versions; only the client call differs.

```java
import com.sap.ai.sdk.orchestration.TranslationConfig;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse translation() {

var inputParams =
    Map.of("exam_type", "Abitur", "topic", "Deutsche Literatur", "num_questions", "5");

var systemMessage =
    Message.system(
        "You are an expert study coach creating clear, concise exam notes and practice questions.");
var userMessage =
    Message.user(
        "Generate a study guide for the {{?exam_type}} exam on {{?topic}}.\n\nInclude {{?num_questions}} practice questions.");

// Supported language pairs:
// https://help.sap.com/docs/translation-hub/sap-translation-hub/supported-languages?version=Cloud#translation-provider-sap-machine-translation
var configWithTranslation =
    config
        .withInputTranslationConfig(
            TranslationConfig.translateInputTo("en-US")
                .applyToPlaceholders("exam_type", "topic")   // only translate these placeholders
                .withSourceLanguage("de-DE"))
        .withOutputTranslationConfig(
            TranslationConfig.translateOutputTo("de-DE").withSourceLanguage("en-US"));

var prompt = PromptTemplate.create(systemMessage, userMessage).withInputParameters(inputParams);
return client.chatCompletion().config(configWithTranslation).promptTemplate(prompt).execute();
```

---

## Citations (Perplexity SONAR)

```java
import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.SONAR;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse citations() {

var prompt = PromptTemplate.create("Where does \"Hello World\" come from?");  // v2
// var prompt = new OrchestrationPrompt("Where does \"Hello World\" come from?");  // v1
var sonarConfig = new OrchestrationModuleConfig(SONAR);  // v2
// var sonarConfig = new OrchestrationModuleConfig().withLlmConfig(SONAR);  // v1
return client.chatCompletion().config(sonarConfig).promptTemplate(prompt).execute();  // v2
// return client.chatCompletion(prompt, sonarConfig);  // v1
// Citations are included in the response content
```

---

## Low-Level API (v2 only)

The low-level API gives direct access to `CompletionPostRequest` and its variants, useful for
advanced scenarios or when you need to pass a request object you built manually.

```java
import com.sap.ai.sdk.orchestration.model.CompletionRequestConfigurationReferenceById;
import com.sap.ai.sdk.orchestration.model.CompletionRequestConfigurationReferenceByIdConfigRef;
import com.sap.ai.sdk.orchestration.model.CompletionRequestConfigurationReferenceByNameScenarioVersion;
import com.sap.ai.sdk.orchestration.model.CompletionRequestConfigurationReferenceByNameScenarioVersionConfigRef;

// From sample-code/spring-app/.../OrchestrationService.java:

// Stream deltas with inline config (built from PromptTemplate + OrchestrationModuleConfig)
// public Stream<OrchestrationChatCompletionDelta> streamDeltasWithInlineConfig(String famousPhrase)
var prompt = PromptTemplate.create(famousPhrase + " Why is this phrase so famous?");
var config = new OrchestrationModuleConfig(GPT_5_MINI);
var request = OrchestrationClient.toCompletionPostRequest(prompt, config);
return client.chatCompletion().lowLevel().request(request).executeStreamDeltas();

// Stream deltas with config referenced by ID
// public Stream<OrchestrationChatCompletionDelta> streamDeltasWithReferenceById()
var request =
    CompletionRequestConfigurationReferenceById.create()
        .configRef(CompletionRequestConfigurationReferenceByIdConfigRef.create().id(id))
        .placeholderValues(Map.of("phrase", "Hello World"));
return client.chatCompletion().lowLevel().request(request).executeStreamDeltas();

// Stream deltas with config referenced by scenario/name/version
// public Stream<OrchestrationChatCompletionDelta> streamDeltasWithReferenceByScenario()
var request =
    CompletionRequestConfigurationReferenceByNameScenarioVersion.create()
        .configRef(
            CompletionRequestConfigurationReferenceByNameScenarioVersionConfigRef.create()
                .scenario("sdk-test-scenario")
                .name("test-config-for-OrchestrationTest")
                .version("0.0.1"))
        .placeholderValues(Map.of("phrase", "Hello World"));
return client.chatCompletion().lowLevel().request(request).executeStreamDeltas();
```

---

## OrchestrationConfigReference (run a stored orchestration config by name)

### [v2]

```java
import com.sap.ai.sdk.orchestration.OrchestrationConfigReference;
import com.sap.ai.sdk.orchestration.SystemMessage;

// From sample-code/spring-app/.../OrchestrationService.java:
// public OrchestrationChatResponse executeConfigFromReference() {

var configRef = OrchestrationConfigReference.fromScenario("sdk-test-scenario")
    .name("test-config-for-OrchestrationTest")
    .version("0.0.1")
    .andInputParameters(Map.of("phrase", "Hello World"))
    .withMessageHistory(List.of(new SystemMessage("Start every sentence with an emoji.")));

return client.chatCompletion().configReference(configRef).execute();
```
