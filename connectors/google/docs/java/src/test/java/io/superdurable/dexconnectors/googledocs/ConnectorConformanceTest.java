// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
  private static final ObjectMapper JSON = new ObjectMapper();

  ConnectorConformanceTest() {
    super(
        "../../../../conformance/connectors/google/docs/scenarios.json",
        "https://docs.googleapis.com",
        "google-docs",
        new HashSet<>(
            Arrays.asList(
                "getDocumentText", "appendText", "replaceDocumentText", "createDocument")),
        "docs-token-SENTINEL",
        "",
        "");
  }

  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> token,
      ProviderHttpTransport http,
      int limit)
      throws Exception {
    DocsClient docs = client(token, http);
    JsonNode input = scenario.required("input");
    return docs.getDocumentText().invoke(call, JSON.treeToValue(input, GetDocumentTextInput.class));
  }

  private DocsClient client(CredentialProvider<SecretString> token, ProviderHttpTransport http) {
    return new DocsClient(
        "https://docs.googleapis.com",
        8 << 20,
        1 << 20,
        c ->
            DocsCredentials.oauth("", new SecretString(""), token.resolve(c), new SecretString("")),
        http);
  }

  @Override
  protected boolean replayMutation(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      java.util.function.IntSupplier attempted,
      java.util.function.IntSupplier sent)
      throws Exception {
    DocsClient client = client(credentials, transport);
    JsonNode input = scenario.required("input");
    switch (scenario.path("operation").asText()) {
      case "createDocument":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.createDocument(),
            call,
            JSON.treeToValue(input, CreateDocumentInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "appendText":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.appendText(),
            call,
            JSON.treeToValue(input, AppendTextInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "replaceDocumentText":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.replaceDocumentText(),
            call,
            JSON.treeToValue(input, ReplaceDocumentTextInput.class),
            scenario,
            attempted,
            sent);
        return true;
      default:
        return false;
    }
  }

  @Override
  protected String requestOrigin(String path) {
    return path.startsWith("/v1/documents")
        ? "https://docs.googleapis.com"
        : "https://www.googleapis.com";
  }
}
