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

import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.GPT_41_MINI;
import com.sap.ai.sdk.orchestration.OrchestrationAiModel;
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.PromptTemplate;

public class ChatOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        var client = new OrchestrationClient();

        var config = new OrchestrationModuleConfig(
                GPT_41_MINI
                        .withParam(OrchestrationAiModel.Parameter.TEMPERATURE, 0.3)
                        .withParam(OrchestrationAiModel.Parameter.MAX_TOKENS, 512));

        var prompt = PromptTemplate.create("What is SAP AI Core?");

        var response = client.chatCompletion()
                .config(config)
                .promptTemplate(prompt)
                .execute();

        System.out.println(response.getContent());
    }
}
