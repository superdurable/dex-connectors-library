// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.time.Duration;
import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
  private static final String ORIGIN = "https://fixture.opensearch.com";

  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/opensearch/scenarios.json",
        ORIGIN,
        "opensearch",
        new HashSet<>(
            Arrays.asList("indexDocument", "deleteDocument", "getDocument", "searchDocuments")),
        "dex_reader",
        "",
        "");
  }

  private OpenSearchClient client(
      CredentialProvider<SecretString> credential, ProviderHttpTransport transport, int limit) {
    return new OpenSearchClient(
        new OpenSearchClient.Config(ORIGIN, Duration.ZERO, limit, 0),
        call ->
            new OpenSearchClient.Credentials(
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
    OpenSearchClient client = client(credentials, transport, 1 << 22);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "indexDocument":
        MutationScenarios.replay(
            client.indexDocument(),
            call,
            OpenSearchClient.JSON.treeToValue(input, IndexDocumentInput.class),
            scenario,
            attempted,
            sent);
        break;
      case "deleteDocument":
        MutationScenarios.replay(
            client.deleteDocument(),
            call,
            OpenSearchClient.JSON.treeToValue(input, DeleteDocumentInput.class),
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
    OpenSearchClient client = client(credentials, transport, limit);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "getDocument":
        return client
            .getDocument()
            .invoke(call, OpenSearchClient.JSON.treeToValue(input, GetDocumentInput.class));
      case "searchDocuments":
        return client
            .searchDocuments()
            .invoke(call, OpenSearchClient.JSON.treeToValue(input, SearchDocumentsInput.class));
      default:
        throw new AssertionError("Unknown OpenSearch query");
    }
  }
}
