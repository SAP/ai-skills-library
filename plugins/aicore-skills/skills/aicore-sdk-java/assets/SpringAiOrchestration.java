/**
 * Spring AI integration with SAP AI SDK — Orchestration service
 *
 * Maven dependencies (pom.xml):
 *   <dependency>
 *     <groupId>com.sap.ai.sdk</groupId>
 *     <artifactId>orchestration</artifactId>
 *     <version>2.0.0</version>
 *   </dependency>
 *   <!-- Requires Spring AI 2.0.1 or later -->
 *   <dependency>
 *     <groupId>org.springframework.ai</groupId>
 *     <artifactId>spring-ai-openai-spring-boot-starter</artifactId>
 *     <version>2.0.1</version>
 *   </dependency>
 *
 * Credentials: set AICORE_SERVICE_KEY env var to your AI Core service key JSON.
 * See: https://sap.github.io/ai-sdk/docs/java/connecting-to-ai-core
 */

import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.GPT_41_MINI;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.spring.OrchestrationChatModel;
import com.sap.ai.sdk.orchestration.spring.OrchestrationChatOptions;
import com.sap.ai.sdk.orchestration.spring.OrchestrationSpringEmbeddingModel;
import com.sap.ai.sdk.orchestration.OrchestrationEmbeddingModel;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.embedding.EmbeddingOptions;

public class SpringAiOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        ChatModel client = new OrchestrationChatModel();

        var config = new OrchestrationModuleConfig(GPT_41_MINI);
        var options = new OrchestrationChatOptions(config);

        // Simple chat completion
        var prompt = new Prompt("What is the capital of France?", options);
        ChatResponse response = client.call(prompt);
        System.out.println(response.getResult().getOutput().getText());

        // Streaming — returns Flux<ChatResponse>
        var streamPrompt = new Prompt("Give me the first 10 Fibonacci numbers.", options);
        client.stream(streamPrompt)
                .doOnNext(chunk -> System.out.print(chunk.getResult().getOutput().getText()))
                .blockLast();

        // Embeddings via Spring AI EmbeddingModel
        var embedOptions = EmbeddingOptions.builder()
                .model(OrchestrationEmbeddingModel.TEXT_EMBEDDING_3_SMALL.name())
                .build();
        float[] vector = new OrchestrationSpringEmbeddingModel(embedOptions)
                .embed("SAP AI Core enables enterprise AI deployments.");
        System.out.println("Embedding dimensions: " + vector.length);
    }
}
