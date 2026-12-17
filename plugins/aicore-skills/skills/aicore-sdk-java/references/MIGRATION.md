# Migration Guide: SAP AI SDK for Java v1 → v2

> Online migration guide: https://sap.github.io/ai-sdk/docs/java/migration-guide

## Dependency Updates

Minimum versions required after upgrading to v2:

| Dependency | Minimum Version |
|---|---|
| `com.github.victools:jsonschema-generator` | `5.0.0` |
| `com.github.victools:jsonschema-module-jackson` | `5.0.0` |
| `com.github.victools:jsonschema-module-swagger-2` | `5.0.0` |
| `com.networknt:json-schema-validator` | `3.0.1` |

### Spring AI MCP autoconfiguration

```xml
<!-- Remove -->
<dependency>
  <groupId>org.springframework.ai</groupId>
  <artifactId>spring-ai-autoconfigure-mcp-client</artifactId>
</dependency>

<!-- Add -->
<dependency>
  <groupId>org.springframework.ai</groupId>
  <artifactId>spring-ai-autoconfigure-mcp-client-common</artifactId>
  <version>2.0.1</version>
</dependency>
```

---

## OpenAI API Changes

The legacy OpenAI API has been replaced by a generated API. Request classes moved to
`com.sap.ai.sdk.foundationmodels.openai.generated.model`.

| Previous API | Replacement |
|---|---|
| `OpenAiClient.chatCompletion(String)` | `OpenAiClient.chatCompletion(OpenAiChatCompletionRequest)` |
| `OpenAiClient.chatCompletion(OpenAiChatCompletionParameters)` | `OpenAiClient.chatCompletion(OpenAiChatCompletionRequest)` |
| `OpenAiClient.streamChatCompletionDeltas(OpenAiChatCompletionParameters)` | `OpenAiClient.streamChatCompletionDeltas(OpenAiChatCompletionRequest)` |
| `embedding(OpenAiEmbeddingParameters)` | `embedding(OpenAiEmbeddingRequest)` |
| `OpenAiClient.withApiVersion(String)` | Removed — set internally now |

**Removed OpenAI model constants:** `DALL_E_3`, `GPT_35_TURBO` variants, `GPT_4` variants,
`GPT_4O_MINI`, `O3_MINI`, `O1`, `TEXT_EMBEDDING_ADA_002`.

---

## Spring AI 2.0.1 Changes

### Tool execution

`isInternalToolExecutionEnabled` is removed. Route through `ChatClient` instead:

```java
// Before:
options.setInternalToolExecutionEnabled(true);
chatModel.call(prompt);

// After:
ChatClient.builder(chatModel).build().prompt(prompt).call().chatResponse();
```

### Immutable options

`OrchestrationChatOptions` is now immutable. Use `.mutate().build()` for per-request settings:

```java
// Before:
OrchestrationChatOptions options = new OrchestrationChatOptions(config);
options.setToolCallbacks(...);  // no longer available

// After:
OrchestrationChatOptions options = new OrchestrationChatOptions(config)
    .mutate()
    .toolCallbacks(ToolCallbacks.from(new MyTool()))
    .build();
```

Tool callbacks are applied automatically by `OrchestrationChatModel`.

---

## Orchestration API Changes

### Class renames

| v1 class | v2 replacement |
|---|---|
| `OrchestrationPrompt` | `PromptTemplate` (sealed abstract) — use `PromptTemplate.create()` factory |
| `TemplateConfig` / `OrchestrationTemplate` / `OrchestrationTemplateReference` | `PromptTemplate` / `LocalPromptTemplate` / `PromptTemplateReference` |

### Method substitutions

| Previous API | Replacement |
|---|---|
| `new OrchestrationModuleConfig().withLlmConfig(GPT_5)` | `new OrchestrationModuleConfig(GPT_5)` |
| `OrchestrationPrompt` | `PromptTemplate.create(String)` or `PromptTemplate.create(Message, Message...)` |
| `OrchestrationTemplate.withTemplate(List<ChatMessage>)` | `LocalPromptTemplate.withMessages(Message...)` |
| `OrchestrationPrompt.messageHistory(...)` | `LocalPromptTemplate.withMessageHistory(...)` |
| `OrchestrationConfigReference.withTemplateParameters(...)` | `.andInputParameters(...)` on the completed reference |
| `OrchestrationChatOptions.getConfigWithCallbacks()` | `withCallbacks(LocalPromptTemplate)` |
| `client.executeRequest(request)` | `client.chatCompletion().lowLevel().request(request).execute()` |
| `client.streamChatCompletionDeltas(request)` | `client.chatCompletion().lowLevel().request(request).executeStreamDeltas()` |
| `client.embed(orchestrationEmbeddingRequest)` | `client.embeddings().request(orchestrationEmbeddingRequest).execute()` |
| `client.embed(embeddingsPostRequest)` | `client.embeddings().lowLevel().request(embeddingsPostRequest).execute()` |
| `client.chatCompletionUsingReference(reference)` | `client.chatCompletion().configReference(reference).execute()` |

**Removed orchestration model constants:** 30+ deprecated models including IBM Granite, Mistral,
Llama variants, older Claude variants, Titan, older GPT models, Gemini variants, Deepseek R1.

### Templates and execution pattern

```java
// Before:
var template = TemplateConfig.create()
    .withMessages(Message.system("Translate into {{?language}}"));
var prompt = new OrchestrationPrompt(parameters, Message.user("Hello"))
    .messageHistory(history);
var response = client.chatCompletion(prompt, config.withTemplateConfig(template));

// After:
var template = PromptTemplate.create(
    Message.system("Translate into {{?language}}"), Message.user("Hello"))
    .withInputParameters(parameters)
    .withMessageHistory(history);
var response = client.chatCompletion()
    .config(config)
    .promptTemplate(template)
    .execute();
```

### Prompt Registry references

```java
// Reference by id or scenario (unchanged shape, different class):
var template = PromptTemplate.reference().byId("template-id")
    .andInputParameters(parameters);
// or:
// PromptTemplate.reference().byScenario("translation").name("translator")
//     .version("0.0.1").andInputParameters(parameters)
```

### Stored orchestration config reference

```java
// Before:
var reference = OrchestrationConfigReference.fromScenario("translation")
    .name("translator-config").version("0.0.1")
    .withTemplateParameters(parameters);
var response = client.chatCompletionUsingReference(reference);

// After:
var reference = OrchestrationConfigReference.fromScenario("translation")
    .name("translator-config").version("0.0.1")
    .andInputParameters(parameters);
var response = client.chatCompletion().configReference(reference).execute();
```

---

## Prompt Registry Client Consolidation

`OrchestrationConfigClient` and `PromptClient` are unified into `PromptRegistryClient`.

```java
// OrchestrationConfigClient replacement:
var orchestrationConfigsClient = new PromptRegistryClient().orchestrationConfig();
var configs = orchestrationConfigsClient.listOrchestrationConfigs();

// PromptClient replacement:
var promptClient = new PromptRegistryClient().prompt();
var templates = promptClient.listPromptTemplates();
```

---

## Before / After Examples

### Simple chat

```java
// Before (v1):
var config = new OrchestrationModuleConfig()
    .withLlmConfig(OrchestrationAiModel.GPT_41_MINI);
var prompt = new OrchestrationPrompt("What is SAP AI Core?");
var response = client.chatCompletion(prompt, config);
System.out.println(response.getContent());

// After (v2):
var config = new OrchestrationModuleConfig(OrchestrationAiModel.GPT_41_MINI);
var prompt = PromptTemplate.create("What is SAP AI Core?");
var response = client.chatCompletion()
    .config(config)
    .promptTemplate(prompt)
    .execute();
System.out.println(response.getContent());
```

### Streaming

```java
// Before (v1):
try (var stream = client.streamChatCompletion(prompt, config)) {
    stream.forEach(chunk -> System.out.print(chunk));
}

// After (v2):
try (var stream = client.chatCompletion()
        .config(config)
        .promptTemplate(prompt)
        .executeStream()) {
    stream.forEach(chunk -> System.out.print(chunk));
}
```

### Multi-turn (message history)

```java
// Before (v1):
var firstResponse = client.chatCompletion(firstPrompt, config);
var secondPrompt = new OrchestrationPrompt("follow-up")
    .messageHistory(firstResponse.getAllMessages());
var secondResponse = client.chatCompletion(secondPrompt, config);

// After (v2):
var clientWithConfig = client.chatCompletion().config(config);
var firstResponse = clientWithConfig.promptTemplate(
    PromptTemplate.create("first question")).execute();
var secondResponse = clientWithConfig.promptTemplate(
    PromptTemplate.create("follow-up")
        .withMessageHistory(firstResponse.getAllMessages())).execute();
```

### Embeddings

```java
// Before (v1):
var request = OrchestrationEmbeddingRequest.forModel(TEXT_EMBEDDING_3_SMALL)
    .forInputs(texts);
var response = client.embed(request);

// After (v2):
var request = OrchestrationEmbeddingRequest.forModel(TEXT_EMBEDDING_3_SMALL)
    .forInputs(texts);
var response = client.embeddings().request(request).execute();
```
