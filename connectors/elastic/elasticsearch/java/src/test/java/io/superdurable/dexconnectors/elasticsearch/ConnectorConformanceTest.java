// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.time.Duration;
import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
  private static final String ORIGIN = "https://fixture.elasticsearch.com";

  private static final Set<String> OPERATIONS =
      new HashSet<>(
          Arrays.asList(
              "indexDocument",
              "deleteDocument",
              "getDocument",
              "searchDocuments",
              "createIndex",
              "deleteIndex",
              "getIndex",
              "listIndices",
              "updateDocument",
              "createDocument"));

  @Override
  protected boolean includesOperation(String operation) {
    return OPERATIONS.contains(operation);
  }

  ConnectorConformanceTest() {
    super(
        "../../../../conformance/connectors/elastic/elasticsearch/scenarios.json",
        ORIGIN,
        "elasticsearch",
        OPERATIONS,
        "dex_reader",
        "listIndices-missing-username",
        "");
  }

  private ElasticsearchClient client(
      CredentialProvider<SecretString> credential, ProviderHttpTransport transport, int limit) {
    return new ElasticsearchClient(
        new ElasticsearchClient.Config(ORIGIN, Duration.ZERO, limit, 0),
        call ->
            new ElasticsearchClient.Credentials(
                credential.resolve(call).reveal(), new SecretString("fake-password")),
        transport);
  }

  @Override
  protected boolean replayMutation(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      IntSupplier attempted,
      IntSupplier sent)
      throws Exception {
    ElasticsearchClient client = client(credentials, transport, 1 << 22);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "updateDocument":
        MutationScenarios.replay(
            client.updateDocument(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, UpdateDocumentInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "createDocument":
        MutationScenarios.replay(
            client.createDocument(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, CreateDocumentInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "indexDocument":
        MutationScenarios.replay(
            client.indexDocument(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, IndexDocumentInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "createIndex":
        MutationScenarios.replay(
            client.createIndex(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, IndexNameInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "deleteIndex":
        MutationScenarios.replay(
            client.deleteIndex(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, IndexNameInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "deleteDocument":
        MutationScenarios.replay(
            client.deleteDocument(),
            call,
            ElasticsearchClient.JSON.treeToValue(input, DeleteDocumentInput.class),
            scenario,
            attempted,
            sent);
        break;
      default:
        return false;
    }
    return true;
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    ElasticsearchClient client = client(credentials, transport, limit);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "getIndex":
        return client
            .getIndex()
            .invoke(call, ElasticsearchClient.JSON.treeToValue(input, IndexNameInput.class));
      case "listIndices":
        return client
            .listIndices()
            .invoke(call, ElasticsearchClient.JSON.treeToValue(input, ListIndicesInput.class));
      case "getDocument":
        return client
            .getDocument()
            .invoke(call, ElasticsearchClient.JSON.treeToValue(input, GetDocumentInput.class));
      case "searchDocuments":
        return client
            .searchDocuments()
            .invoke(call, ElasticsearchClient.JSON.treeToValue(input, SearchDocumentsInput.class));
      default:
        throw new AssertionError("Unknown Elasticsearch query");
    }
  }
}
