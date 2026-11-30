// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.*;

final class ContractQuery<I, O> implements Query<I, O> {
  private final DeelClient client;
  private final String operation;
  private final QueryDefinition definition;
  private final boolean hasNotFound;
  private final String successBranch;
  private final Function<I, String> path;
  private final BiFunction<I, JsonNode, O> project;
  private final Supplier<O> empty;

  ContractQuery(
      DeelClient client,
      String operation,
      Function<I, String> path,
      BiFunction<I, JsonNode, O> project,
      Supplier<O> empty) {
    this.client = client;
    this.operation = operation;
    this.successBranch = "getContract".equals(operation) ? "found" : "listed";
    this.path = path;
    this.project = project;
    this.empty = empty;
    definition = DeelClient.definition(operation, QueryDefinition.class);
    definition.validate();
    hasNotFound =
        definition.getBranches().stream().anyMatch(branch -> "notFound".equals(branch.getId()));
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
    String requestPath = input == null ? null : path.apply(input);
    if (requestPath == null)
      return branch("defect", FailureKind.VALIDATION, "Invalid Deel query input");
    try (ProviderHttpResponse response = client.read(call, requestPath)) {
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
      if (status == 404 && hasNotFound)
        return branch("notFound", FailureKind.NOT_FOUND, "Deel did not expose the contract");
      if (status != 200)
        return branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, "Deel rejected the request");
      byte[] body = response.readBoundedBody(client.byteLimit());
      try {
        JsonNode wire = DeelClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
        return QueryAttempt.branch(
            successBranch, project.apply(input, wire), Receipt.empty(), null);
      } catch (IOException | IllegalArgumentException invalid) {
        return branch("invalidResponse", FailureKind.PROTOCOL, "Invalid Deel contract response");
      }
    } catch (DeelClient.CredentialFailure invalid) {
      return branch("defect", FailureKind.AUTHENTICATION, "Invalid Deel credentials");
    } catch (BodyTooLargeException oversized) {
      return branch(
          "invalidResponse",
          FailureKind.RESPONSE_TOO_LARGE,
          "Deel response exceeded the configured limit");
    } catch (IOException unavailable) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  private QueryAttempt<O> branch(String branch, FailureKind kind, String message) {
    return QueryAttempt.branch(
        branch, empty.get(), Receipt.empty(), new Failure(kind, "deel", operation, message));
  }

  private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(new Failure(kind, "deel", operation, "Deel request failed"), delay);
  }
}
