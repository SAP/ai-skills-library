/**
 * Maven dependency (pom.xml):
 *   <dependency>
 *     <groupId>com.sap.ai.sdk</groupId>
 *     <artifactId>orchestration</artifactId>
 *     <version>2.0.0</version>
 *   </dependency>
 *
 * Credentials: set AICORE_SERVICE_KEY env var to your AI Core service key JSON,
 * or run 'aicore configure' (Python CLI) to use ~/.aicore/config.json.
 * See: https://sap.github.io/ai-sdk/docs/java/connecting-to-ai-core
 */

import com.sap.ai.sdk.orchestration.Message;
import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.GPT_41_MINI;
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.PromptTemplate;

public class MultiTurnOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        var client = new OrchestrationClient();
        var config = new OrchestrationModuleConfig(GPT_41_MINI);
        var clientWithConfig = client.chatCompletion().config(config);

        // Turn 1
        var firstPrompt = PromptTemplate.create(Message.user("Tell me about Tokyo."));
        var firstResponse = clientWithConfig.promptTemplate(firstPrompt).execute();
        System.out.println("Turn 1: " + firstResponse.getContent());

        // Turn 2 — pass the full history back via withMessageHistory(getAllMessages())
        var followUpPrompt = PromptTemplate.create(Message.user("What is the typical food there?"))
                .withMessageHistory(firstResponse.getAllMessages());
        var followUpResponse = clientWithConfig.promptTemplate(followUpPrompt).execute();
        System.out.println("Turn 2: " + followUpResponse.getContent());
    }
}
