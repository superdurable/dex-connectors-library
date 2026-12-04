// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import org.junit.jupiter.api.Test;

class CredentialFailureTest {
  private static final Call CALL =
      Call.create(
          CallId.of("388bc80a-92a6-58f1-a542-b505391c071d"),
          new ConnectionRef("opensearch", "opensearch"),
          new OperationRef("opensearch", "getDocument"),
          null,
          1);

  private static QueryAttempt<RetrievedDocument> resolve(
      CredentialProvider<OpenSearchClient.Credentials> credentials) throws Exception {
    OpenSearchClient client =
        new OpenSearchClient(
            new OpenSearchClient.Config("https://cluster.example"),
            credentials,
            request -> {
              throw new AssertionError("unexpected provider request");
            });
    return client.getDocument().invoke(CALL, new GetDocumentInput("products", "sku-42"));
  }

  @Test
  void retriesTransientErrorsBeforeDispatch() throws Exception {
    QueryAttempt<?> missing =
        resolve(call -> {
          throw new IllegalArgumentException("connection is not configured");
        });
    assertTrue(missing.isRetry());
    assertEquals(FailureKind.AVAILABILITY, missing.getFailure().getKind());
    assertTrue(
        resolve(
                call -> {
                  throw new IOException("store unavailable");
                })
            .isRetry());
  }

  @Test
  void selectsDefectForTerminalCredentialsBeforeDispatch() throws Exception {
    for (RuntimeException error :
        new RuntimeException[] {
          new ReauthorizationRequiredException(),
          new ConnectionNotSelectedException(),
          new CredentialBrokerRejectedException("denied")
        }) {
      QueryAttempt<?> attempt =
          resolve(call -> {
            throw error;
          });
      assertEquals("defect", attempt.getBranch());
      assertEquals(FailureKind.AUTHENTICATION, attempt.getFailure().getKind());
    }
    assertEquals(
        "defect",
        resolve(
                call -> {
                  throw new ObjectNotFoundException("missing");
                })
            .getBranch());
    assertEquals(
        "defect",
        resolve(call -> new OpenSearchClient.Credentials("user", new SecretString("")))
            .getBranch());
  }
}
