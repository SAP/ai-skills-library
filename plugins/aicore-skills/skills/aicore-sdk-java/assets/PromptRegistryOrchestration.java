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
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.PromptTemplate;
import com.sap.ai.sdk.orchestration.PromptTemplateReference;
import static com.sap.ai.sdk.orchestration.PromptTemplateReference.ScopeEnum.RESOURCE_GROUP;
import java.util.Map;

public class PromptRegistryOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        var client = new OrchestrationClient();
        var config = new OrchestrationModuleConfig(GPT_41_MINI);

        // --- Option A: look up a template by its UUID (tenant-scoped) ---
        var refById = PromptTemplate.reference()
                .byId("21cb1358-0bf1-4f43-870b-00f14d0f9f16")
                .andInputParameters(Map.of("language", "Italian", "input", "SAP AI Core"));

        var responseById = client.chatCompletion()
                .config(config)
                .promptTemplate(refById)
                .execute();
        System.out.println("By ID: " + responseById.getContent());

        // --- Option B: look up a template by scenario + name + version (tenant-scoped) ---
        var refByScenario = PromptTemplate.reference()
                .byScenario("my-scenario")
                .name("my-template-name")
                .version("0.0.1")
                .andInputParameters(Map.of("language", "Italian", "input", "Machine learning"));

        var responseByScenario = client.chatCompletion()
                .config(config)
                .promptTemplate(refByScenario)
                .execute();
        System.out.println("By scenario: " + responseByScenario.getContent());

        // --- Option C: look up a template by UUID (resource-group-scoped) ---
        // Use withResourceGroup() to target a specific resource group's template registry.
        var clientWithRG = client.withResourceGroup("my-resource-group", "orchestration");
        var refByIdRG = PromptTemplate.reference()
                .byId("8bf72116-11ab-41bb-8933-8be56f59cb67")
                .andInputParameters(Map.of("categories", "Finance, Tech, Sports", "inputExample", "SAP buys company"))
                .withScope(RESOURCE_GROUP);

        var responseByIdRG = clientWithRG.chatCompletion()
                .config(config)
                .promptTemplate(refByIdRG)
                .execute();
        System.out.println("By ID (resource group): " + responseByIdRG.getContent());

        // --- Option D: look up a template by scenario + name + version (resource-group-scoped) ---
        var refByScenarioRG = PromptTemplate.reference()
                .byScenario("categorization")
                .name("example-prompt-template")
                .version("0.0.1")
                .andInputParameters(Map.of("categories", "Finance, Tech, Sports", "inputExample", "SAP buys company"))
                .withScope(RESOURCE_GROUP);

        var responseByScenarioRG = clientWithRG.chatCompletion()
                .config(config)
                .promptTemplate(refByScenarioRG)
                .execute();
        System.out.println("By scenario (resource group): " + responseByScenarioRG.getContent());
    }
}
