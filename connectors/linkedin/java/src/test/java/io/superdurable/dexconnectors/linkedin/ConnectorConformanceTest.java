// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/linkedin/scenarios.json",
        "https://api.linkedin.com",
        "linkedin",
        "getAuthenticatedProfile",
        "one-use-token",
        "missing-credential",
        "");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    LinkedInClient client =
        new LinkedInClient(
            c ->
                new LinkedInCredentials(
                    "", new SecretString(""), credentials.resolve(c), new SecretString("")),
            "https://api.linkedin.com/v2/userinfo",
            transport,
            limit);
    return client.getAuthenticatedProfile().invoke(call, new GetAuthenticatedProfileInput());
  }
}
