# SAP GenAI Hub for Python Skill

Generate working Python boilerplate for SAP GenAI Hub using the `sap-ai-sdk-gen` package (import namespace `gen_ai_hub`).

## What This Skill Covers

- **Orchestration service** via `gen_ai_hub.orchestration_v2` — spans base capabilities such as chat, streaming, and embeddings through to advanced features (content filtering, data masking, multimodal/image input, tool calling, reasoning, translation, conversation memory, prompt-registry-backed configs). Full list: `references/SDK_PYTHON.md` → "Advanced orchestration features"
- **Chat, streaming, tool calling, multi-turn, async & embeddings** via the native proxies — `gen_ai_hub.proxy.native.openai` (equivalent native proxies are also available for other providers: `gen_ai_hub.proxy.native.google_genai` and `gen_ai_hub.proxy.native.amazon`)
- **LangChain integration** via `gen_ai_hub.proxy.langchain` — with integrations for OpenAI, Amazon, and Google
- **Native OpenAI Responses API** via `gen_ai_hub.proxy.native.openai.responses`
- **Structured output** via `gen_ai_hub.proxy.native.openai` + Pydantic schemas
- **Batch LLM jobs** via `gen_ai_hub.batch_service.BatchService`
- **Managed prompt templates** via `gen_ai_hub.prompt_registry.PromptTemplateClient`
- **RAG / document grounding** via `gen_ai_hub.document_grounding`
- **Tabular prediction** via `gen_ai_hub.proxy.native.sap.RPTClient`

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- [`sap-ai-sdk-gen`](https://pypi.org/project/sap-ai-sdk-gen/)
- SAP AI Core service key (`AICORE_SERVICE_KEY` environment variable)
