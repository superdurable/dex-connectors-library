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
        new HashSet<>(Arrays.asList("getDocumentText")),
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
    DocsClient docs =
        new DocsClient(
            "https://docs.googleapis.com",
            8 << 20,
            1 << 20,
            c ->
                DocsCredentials.oauth(
                    "", new SecretString(""), token.resolve(c), new SecretString("")),
            http);
    JsonNode input = scenario.required("input");
    return docs.getDocumentText().invoke(call, JSON.treeToValue(input, GetDocumentTextInput.class));
  }

  @Override
  protected boolean includesOperation(String operation) {
    return "getDocumentText".equals(operation);
  }
}
