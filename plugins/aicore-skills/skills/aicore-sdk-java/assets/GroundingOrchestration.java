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

import com.sap.ai.sdk.orchestration.DpiMasking;
import com.sap.ai.sdk.orchestration.Grounding;
import com.sap.ai.sdk.orchestration.Message;
import static com.sap.ai.sdk.orchestration.OrchestrationAiModel.GPT_41_MINI;
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationModuleConfig;
import com.sap.ai.sdk.orchestration.model.DataRepositoryType;
import com.sap.ai.sdk.orchestration.model.DPIEntities;
import com.sap.ai.sdk.orchestration.model.DocumentGroundingFilter;
import com.sap.ai.sdk.orchestration.model.GroundingFilterSearchConfiguration;
import com.sap.ai.sdk.orchestration.model.SearchDocumentKeyValueListPair;
import com.sap.ai.sdk.orchestration.model.SearchSelectOptionEnum;
import java.util.List;

public class GroundingOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        var client = new OrchestrationClient();
        var config = new OrchestrationModuleConfig(GPT_41_MINI);

        // --- Example 1: Vector store — basic ---
        var databaseFilter = DocumentGroundingFilter.create()
                .dataRepositoryType(DataRepositoryType.VECTOR)
                .dataRepositories(List.of("your-data-repository-id"))
                .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(3));

        var groundingConfig = Grounding.create()
                .filters(databaseFilter)
                .metadataParams("*");

        // createGroundingPrompt wraps the user question with grounding instructions
        var prompt = Grounding.createGroundingPrompt("What is SAP AI Core?");

        var response = client.chatCompletion()
                .config(config.withGrounding(groundingConfig))
                .promptTemplate(prompt)
                .execute();
        System.out.println(response.getContent());

        // --- Example 2: Vector store — metadata filter + system message + PII masking ---
        // optional filter for collections: only documents annotated with "document metadata" = "2"
        var documentMetadata = SearchDocumentKeyValueListPair.create()
                .key("document metadata")
                .value("2")
                .addSelectModeItem(SearchSelectOptionEnum.IGNORE_IF_KEY_ABSENT);

        // optional filter for document chunks
        var filteredDatabaseFilter = DocumentGroundingFilter.create()
                .dataRepositoryType(DataRepositoryType.VECTOR)
                .searchConfig(GroundingFilterSearchConfiguration.create().maxChunkCount(1))
                .addDocumentMetadataItem(documentMetadata);

        var filteredGroundingConfig = Grounding.create()
                .filters(filteredDatabaseFilter)
                .metadataParams("*");

        // inject a system message alongside the grounding prompt via withMessageHistory()
        var filteredPrompt = Grounding.createGroundingPrompt("What is the return policy?")
                .withMessageHistory(
                        List.of(Message.system("Add in the response all metadata from grounding.")));

        // optional: mask PII before the grounding service receives the query
        var masking = DpiMasking.anonymization()
                .withEntities(DPIEntities.SENSITIVE_DATA)
                .withMaskGroundingInput(true)
                .withAllowList(List.of("SAP", "Joule"));

        var filteredResponse = client.chatCompletion()
                .config(config.withGrounding(filteredGroundingConfig).withMaskingConfig(masking))
                .promptTemplate(filteredPrompt)
                .execute();
        System.out.println(filteredResponse.getContent());

        // --- Example 3: help.sap.com public repository ---
        // No data repository ID needed — DataRepositoryType.HELP_SAP_COM is a built-in source.
        var helpSapComFilter = DocumentGroundingFilter.create()
                .dataRepositoryType(DataRepositoryType.HELP_SAP_COM);

        var helpGroundingConfig = Grounding.create().filters(helpSapComFilter);
        var helpPrompt = Grounding.createGroundingPrompt("What is SAP AI Core?");

        var helpResponse = client.chatCompletion()
                .config(config.withGrounding(helpGroundingConfig))
                .promptTemplate(helpPrompt)
                .execute();
        System.out.println(helpResponse.getContent());
    }
}
