// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.junit.jupiter.api.Test;

class GuardedDocumentMutationTest {
  private final ObjectMapper json = new ObjectMapper();

  @Test
  void rereadsRevisionAfterGoogleRejectsBatch() throws Exception {
    verifyRejection("rev-policy-7", "unchanged\n", "providerRejected", false);
    verifyRejection("rev-next", "other edit\n", "revisionChanged", false);
    verifyRejection("rev-next", "other edit\nApproved\n", "appended", true);
  }

  private void verifyRejection(
      String currentRevision, String currentText, String branch, boolean alreadyApplied)
      throws Exception {
    ObjectNode document = (ObjectNode) json.readTree(getClass().getResource("/policy.json"));
    List<String> methods = new ArrayList<>();
    DocsClient client =
        new DocsClient(
            "",
            0,
            0,
            call ->
                DocsCredentials.oauth(
                    "",
                    new SecretString(""),
                    new SecretString("local-token"),
                    new SecretString("")),
            request -> {
              methods.add(request.getMethod());
              if (methods.size() == 2)
                return ProviderHttpResponse.buffered(
                    400, ProviderHttpHeaders.EMPTY, "{}".getBytes(StandardCharsets.UTF_8));
              if (methods.size() == 3) {
                document.put("revisionId", currentRevision);
                ArrayNode content = (ArrayNode) document.at("/tabs/0/documentTab/body/content");
                content.removeAll();
                content
                    .addObject()
                    .put("endIndex", currentText.length() + 1)
                    .putObject("paragraph")
                    .putArray("elements")
                    .addObject()
                    .putObject("textRun")
                    .put("content", currentText);
              }
              return ProviderHttpResponse.buffered(
                  200, ProviderHttpHeaders.EMPTY, json.writeValueAsBytes(document));
            });
    Call call =
        Call.create(
            CallId.of("777ea717-1176-4a04-b8bc-8808cf85f49f"),
            new ConnectionRef("google", "google-docs-policies"),
            new OperationRef("google-docs", "appendText"),
            null,
            1);
    MutationAttempt<DocumentEditOutput> outcome =
        client
            .appendText()
            .invoke(call, new AppendTextInput("policyDoc1", "rev-policy-7", "Approved"));
    assertEquals(branch, outcome.getBranch());
    assertEquals(alreadyApplied, outcome.getValue().wasAlreadyApplied);
    assertEquals(Arrays.asList("GET", "POST", "GET"), methods);
  }
}
