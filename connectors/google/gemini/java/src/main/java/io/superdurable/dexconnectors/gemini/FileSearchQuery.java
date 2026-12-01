// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.regex.Pattern;

abstract class FileSearchQuery<I, O> implements Query<I, O> {
  final GeminiClient client;
  private final QueryDefinition definition;
  final String successBranch;

  FileSearchQuery(GeminiClient client, String operation, String successBranch) {
    this.client = client;
    this.successBranch = successBranch;
    definition = GeminiClient.definition(operation, QueryDefinition.class);
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  static final Pattern NAME = Pattern.compile("fileSearchStores/[a-z0-9-]{1,40}");

  static boolean validToken(String value) {
    return value.getBytes(StandardCharsets.UTF_8).length <= 4096
        && value.indexOf('\r') < 0
        && value.indexOf('\n') < 0;
  }

  abstract String path(I input);

  abstract O decode(JsonNode value, I input) throws IOException;

  abstract O empty();

  boolean supportsNotFound() {
    return false;
  }

  @Override
  public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
    String path = input == null ? null : path(input);
    if (path == null) return branch("defect", FailureKind.VALIDATION);
    String key;
    try {
      key = client.credentials.resolve(call).reveal();
      if (!key.matches("[!-~]+")) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (IOException | RuntimeException error) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder("GET", client.origin + path)
            .header("Accept", "application/json")
            .header("X-Goog-Api-Key", key)
            .build();
    try (ProviderHttpResponse response = client.transport.send(request)) {
      int status = response.getStatusCode();
      if (status == 408 || status == 429 || status >= 500) return retry(FailureKind.AVAILABILITY);
      if (status == 404 && supportsNotFound()) return branch("notFound", FailureKind.NOT_FOUND);
      if (status != 200) return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
      byte[] bytes = response.readBoundedBody(client.byteLimit);
      try {
        JsonNode value = GeminiClient.JSON.readTree(bytes);
        if (value == null || !value.isObject())
          throw new IOException("Expected a store response object");
        return QueryAttempt.branch(successBranch, decode(value, input), Receipt.empty(), null);
      } catch (IOException invalid) {
        return branch("invalidResponse", FailureKind.PROTOCOL);
      }
    } catch (BodyTooLargeException large) {
      return branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE);
    } catch (IOException | AddressRefusalException unavailable) {
      return retry(FailureKind.TRANSPORT);
    }
  }

  static String text(JsonNode value, String field) throws IOException {
    JsonNode item = value.path(field);
    if (item.isMissingNode() || item.isNull()) return "";
    if (!item.isTextual()) throw new IOException("Invalid store metadata");
    return item.textValue();
  }

  static FileSearchStore store(JsonNode value) throws IOException {
    String name = text(value, "name");
    if (!NAME.matcher(name).matches()) throw new IOException("Invalid store identity");
    return new FileSearchStore(
        name, text(value, "displayName"), text(value, "embeddingModel"), text(value, "createTime"));
  }

  private QueryAttempt<O> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(name, empty(), Receipt.empty(), failure(kind));
  }

  private QueryAttempt<O> retry(FailureKind kind) {
    return QueryAttempt.retry(failure(kind), Duration.ZERO);
  }

  private Failure failure(FailureKind kind) {
    return new Failure(
        kind, "google", "fileSearchStores", "Gemini store query could not be completed");
  }
}
