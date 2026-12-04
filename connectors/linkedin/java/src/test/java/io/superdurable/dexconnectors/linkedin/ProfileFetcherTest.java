// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.Test;

class ProfileFetcherTest {
  @Test
  void replaysUserInfoPollsAgainstGoCursors() throws Exception {
    ObjectMapper json = new ObjectMapper();
    JsonNode fixture;
    try (InputStream input = getClass().getResourceAsStream("/linkedin-profile-go.json")) {
      fixture = json.readTree(input);
    }
    Clock clock =
        Clock.fixed(Instant.parse(fixture.required("observedAt").asText()), ZoneOffset.UTC);
    String cursor = "";
    for (JsonNode step : fixture.required("steps")) {
      String name = step.required("name").asText();
      LinkedInClient client =
          new LinkedInClient(
              call ->
                  new LinkedInCredentials(
                      "", new SecretString(""), new SecretString("token"), new SecretString("")),
              "https://api.linkedin.com/v2/userinfo",
              req -> {
                assertEquals("GET", req.getMethod());
                assertEquals("Bearer token", req.getHeaders().get("Authorization"));
                Map<String, List<String>> headers = new HashMap<>();
                if (step.has("retryAfter"))
                  headers.put(
                      "Retry-After", Collections.singletonList(step.get("retryAfter").asText()));
                return ProviderHttpResponse.buffered(
                    step.path("status").asInt(200),
                    new ProviderHttpHeaders(headers),
                    Base64.getDecoder().decode(step.path("body").asText("")));
              },
              1048576);
      ProfileFetcher fetcher =
          new ProfileFetcher(client, new ConnectionRef("linkedin", "linkedin-watcher"), clock);
      String token = step.path("seed").asBoolean() ? null : step.path("cursor").asText(cursor);
      if (step.has("error")) {
        String error = step.required("error").asText();
        if (error.equals("cursorInvalid"))
          assertThrows(ProfileCursor.InvalidCursor.class, () -> fetcher.fetch(token), name);
        else if (error.startsWith("rateLimited:")) {
          Duration delay =
              assertThrows(ProfileFetcher.RateLimited.class, () -> fetcher.fetch(token), name)
                  .retryAfter;
          assertEquals(
              Duration.parse(
                  "PT" + error.substring("rateLimited:".length()).toUpperCase(Locale.ROOT)),
              delay);
        } else
          assertEquals(
              error,
              assertThrows(IOException.class, () -> fetcher.fetch(token), name).getMessage());
        continue;
      }
      ProfileCursor.Observation result = fetcher.fetch(token);
      cursor = result.cursor.token();
      assertEquals(step.required("next").asText(), cursor, name);
      if (step.path("changes").size() == 0) {
        assertNull(result.event, name);
        continue;
      }
      JsonNode change = step.required("changes").get(0);
      assertEquals(change.required("id").asText(), result.event.getId(), name);
      assertEquals(
          Instant.parse(change.required("occurredAt").asText()),
          result.event.getOccurredAt().toInstant());
      assertEquals(
          json.readTree(change.required("payload").asText()),
          json.valueToTree(result.event.getPayload()));
    }
  }
}
