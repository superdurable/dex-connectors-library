// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
import org.junit.jupiter.api.Test;

class LinkedInAuthorizationTest {
  private static final String CONNECTION = "linkedin-profile";

  @Test
  void rejectsReflectedBearerMaterialInBothOperationsAndPolls() throws Exception {
    LinkedInClient client =
        new LinkedInClient(
            c ->
                new LinkedInCredentials(
                    "",
                    new SecretString(""),
                    new SecretString("secret-bearer"),
                    new SecretString("")),
            "https://api.linkedin.com/v2/userinfo",
            request ->
                ProviderHttpResponse.buffered(
                    200,
                    null,
                    "{\"sub\":\"user\",\"email\":\"a@example.com\",\"email_verified\":true,\"name\":\"secret-\u0062earer\"}"
                        .getBytes(StandardCharsets.UTF_8)),
            1000);
    ConnectionRef connection = new ConnectionRef("linkedin", "test");
    Call call =
        Call.create(
            CallId.of(UUID.randomUUID().toString()),
            connection,
            new OperationRef("linkedin", "getAuthenticatedProfile"),
            null,
            1);
    assertEquals(
        "invalidResponse",
        client
            .getAuthenticatedProfile()
            .invoke(call, new GetAuthenticatedProfileInput())
            .getBranch());
    IOException failure =
        assertThrows(
            IOException.class,
            () -> new ProfileFetcher(client, connection, java.time.Clock.systemUTC()).fetch(null));
    assertFalse(failure.getMessage().contains("secret-bearer"));
  }

  @Test
  void refreshesAndPersistsAnExpiredToken() throws Exception {
    verify(true, false, false, "profileLoaded", "reject", "renew", "read");
  }

  @Test
  void returnsASecondRejectionWithoutRenewingAgain() throws Exception {
    verify(true, true, false, "authorizationRevoked", "reject", "renew", "read");
  }

  @Test
  void requiresExpiryBeforeRenewingRejectedCredentials() throws Exception {
    verify(false, false, false, "authorizationRevoked", "reject");
  }

  @Test
  void oversizedRejectionPrecedesRenewal() throws Exception {
    verify(true, false, true, "invalidResponse", "reject");
  }

  private void verify(
      boolean expiresInFlight,
      boolean rejectsReplacement,
      boolean oversized,
      String branch,
      String... events)
      throws Exception {
    LoadedProject project = ProfileFlowTest.exampleProject("https://api.linkedin.com/v2/userinfo");
    TokenExchange exchange =
        new TokenExchange(project.getConnections(), expiresInFlight, rejectsReplacement, oversized);
    LinkedInClient client = LinkedInClient.fromProject(project, CONNECTION, exchange);
    Call call =
        Call.create(
            CallId.of(UUID.randomUUID().toString()),
            new ConnectionRef("linkedin", CONNECTION),
            new OperationRef("linkedin", "getAuthenticatedProfile"),
            null,
            1);
    QueryAttempt<AuthenticatedProfile> result =
        client.getAuthenticatedProfile().invoke(call, new GetAuthenticatedProfileInput());
    assertEquals(branch, result.getBranch());
    assertEquals(Arrays.asList(events), exchange.events);
    boolean renewed = exchange.events.contains("renew");
    ObjectNode saved =
        exchange.store.readCredentialMaterial(exchange.key).getMaterial().getCredentials();
    assertEquals(renewed ? "replacement" : "one-use-token", saved.path("access_token").asText());
    assertEquals(renewed ? "new-refresh" : "example-refresh", saved.path("refresh_token").asText());
  }

  private static final class TokenExchange implements ProviderHttpTransport {
    final ConnectionStore store;
    final ConnectionKey key = new ConnectionKey("linkedin", CONNECTION);
    final boolean expiresInFlight, rejectsReplacement, oversized;
    final List<String> events = new ArrayList<>();

    TokenExchange(
        ConnectionStore store,
        boolean expiresInFlight,
        boolean rejectsReplacement,
        boolean oversized) {
      this.store = store;
      this.expiresInFlight = expiresInFlight;
      this.rejectsReplacement = rejectsReplacement;
      this.oversized = oversized;
    }

    public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
      if (request.getUrl().equals("https://www.linkedin.com/oauth/v2/accessToken")) {
        assertEquals("POST", request.getMethod());
        assertTrue(
            new String(request.getBody(), StandardCharsets.UTF_8)
                .contains("refresh_token=example-refresh"));
        events.add("renew");
        return json(
            200,
            "{\"access_token\":\"replacement\",\"refresh_token\":\"new-refresh\",\"scope\":\"openid"
                + " profile email\",\"token_type\":\"Bearer\",\"expires_in\":3600}");
      }
      assertEquals("https://api.linkedin.com/v2/userinfo", request.getUrl());
      if ("Bearer one-use-token".equals(request.getHeaders().get("Authorization"))) {
        events.add("reject");
        if (expiresInFlight) {
          ConnectionStore.LoadedMaterial prior = store.readCredentialMaterial(key);
          store.replaceCredential(
              key,
              prior.getConnection().getRevision(),
              new CredentialMaterial(
                  prior.getMaterial().getCredentials(),
                  Rfc3339NanoTimestamp.fromInstant(Instant.EPOCH),
                  "oauth2"));
        }
        return ProviderHttpResponse.buffered(401, null, new byte[oversized ? 4194305 : 0]);
      }
      assertEquals("Bearer replacement", request.getHeaders().get("Authorization"));
      events.add("read");
      return json(
          rejectsReplacement ? 401 : 200,
          "{\"sub\":\"member\",\"email_verified\":true,\"email\":\"a@example.com\"}");
    }

    private ProviderHttpResponse json(int status, String body) {
      return ProviderHttpResponse.buffered(status, null, body.getBytes(StandardCharsets.UTF_8));
    }
  }
}
