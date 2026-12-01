// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.junit.jupiter.api.Test;

class RejectedTokenTest {
  static final String OLD = "old-test-material", FRESH = "new-test-material";

  static DocsCredentials token(String value) {
    return DocsCredentials.oauth(
        "", new SecretString(""), new SecretString(value), new SecretString(""));
  }

  @Test
  void refreshOnceAfterUnauthorized() throws Exception {
    checkRecovery(200, "document title", true, "read");
    checkRecovery(401, "", true, "providerRejected");
    checkRecovery(401, "", false, "providerRejected");
    checkRecovery(200, OLD, true, "invalidResponse");
    checkRecovery(200, FRESH, true, "invalidResponse");
  }

  private static void checkRecovery(
      int secondStatus, String title, boolean canRefresh, String branch) throws Exception {
    List<String> headers = new ArrayList<>();
    List<Call> refreshes = new ArrayList<>();
    RejectedCredentialRefreshingProvider<DocsCredentials> provider =
        new RejectedCredentialRefreshingProvider<DocsCredentials>() {
          public DocsCredentials resolve(Call call) {
            return token(OLD);
          }

          public DocsCredentials resolveAfterRejection(
              Call call, CredentialRefreshDriver<DocsCredentials> driver) throws IOException {
            refreshes.add(call);
            if (!canRefresh) throw new IOException("test exchange unavailable");
            return token(FRESH);
          }
        };
    DocsClient client =
        new DocsClient(
            "https://docs.googleapis.com",
            0,
            0,
            provider,
            request -> {
              headers.add(request.getHeaders().get("Authorization"));
              int status = headers.size() == 1 ? 401 : secondStatus;
              com.fasterxml.jackson.databind.ObjectMapper json =
                  new com.fasterxml.jackson.databind.ObjectMapper();
              com.fasterxml.jackson.databind.node.ObjectNode document =
                  json.createObjectNode().put("documentId", "docA").put("title", title);
              com.fasterxml.jackson.databind.node.ObjectNode tab =
                  document.putArray("tabs").addObject();
              tab.putObject("tabProperties").put("tabId", "t.0");
              tab.putObject("documentTab")
                  .putObject("body")
                  .putArray("content")
                  .addObject()
                  .put("endIndex", 2)
                  .putObject("paragraph");
              String body = status == 200 ? document.toString() : "{}";
              return ProviderHttpResponse.buffered(
                  status, ProviderHttpHeaders.EMPTY, body.getBytes(StandardCharsets.UTF_8));
            });
    Call call =
        Call.create(
            CallId.of("61a2326b-dea4-5c92-987e-58e7d98bc451"),
            new ConnectionRef("google", "forms"),
            new OperationRef("google-docs", "getDocumentText"),
            null,
            1);
    assertEquals(
        branch,
        client.getDocumentText().invoke(call, new GetDocumentTextInput("docA", "")).getBranch());
    assertEquals(Collections.singletonList(call), refreshes);
    assertEquals(
        canRefresh
            ? Arrays.asList("Bearer " + OLD, "Bearer " + FRESH)
            : Collections.singletonList("Bearer " + OLD),
        headers);
  }
}
