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
import com.sap.ai.sdk.orchestration.OrchestrationClient;
import com.sap.ai.sdk.orchestration.OrchestrationEmbeddingRequest;
import static com.sap.ai.sdk.orchestration.OrchestrationEmbeddingModel.TEXT_EMBEDDING_3_SMALL;
import com.sap.ai.sdk.orchestration.model.DPIEntities;
import java.util.List;

public class EmbeddingsOrchestration {

    public static void main(String[] args) {
        // Credentials are auto-loaded from AICORE_SERVICE_KEY or VCAP_SERVICES
        var client = new OrchestrationClient();

        // Optional: anonymize PII before sending text to the embedding model
        // var masking = DpiMasking.anonymization()
        //         .withEntities(DPIEntities.PERSON)
        //         .withAllowList(List.of("SAP", "Joule"));

        var request = OrchestrationEmbeddingRequest
                .forModel(TEXT_EMBEDDING_3_SMALL)
                .forInputs(List.of("SAP AI Core introduction", "Machine learning basics"));
                // .withMasking(masking);  // uncomment to enable masking

        var response = client.embeddings().request(request).execute();

        // getEmbeddingVectors() returns List<float[]> — one vector per input
        List<float[]> vectors = response.getEmbeddingVectors();
        vectors.forEach(vector ->
                System.out.println("Dimensions: " + vector.length)); // typically 1536
    }
}
