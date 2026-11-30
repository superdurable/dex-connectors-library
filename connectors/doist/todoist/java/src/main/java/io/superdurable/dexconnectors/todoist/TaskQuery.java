// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.*;

final class TaskQuery<I, O> implements Query<I, O> {
  private final TodoistClient client;
  private final String operation;
  private final QueryDefinition definition;
  private final boolean hasNotFound;
  private final String successBranch;
  private final Function<I, String> path;
  private final BiFunction<I, JsonNode, O> project;
  private final Supplier<O> empty;

  TaskQuery(
      TodoistClient client,
      String operation,
      Function<I, String> path,
      BiFunction<I, JsonNode, O> project,
      Supplier<O> empty) {
    this.client = client;
    this.operation = operation;
    this.successBranch = "getTask".equals(operation) ? "found" : "listed";
    this.path = path;
    this.project = project;
    this.empty = empty;
    definition = TodoistClient.definition(operation, QueryDefinition.class);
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
      return branch("defect", FailureKind.VALIDATION, "Invalid Todoist query input");
    long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
    final String token;
    try {
      token = client.token(call);
    } catch (TodoistClient.CredentialFailure invalid) {
      return branch("defect", FailureKind.AUTHENTICATION, "Invalid Todoist credentials");
    } catch (TodoistClient.CredentialUnavailable unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
    try (ProviderHttpResponse response = client.send("GET", requestPath, token, deadline)) {
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
      if (status == 404 && hasNotFound)
        return branch("notFound", FailureKind.NOT_FOUND, "Todoist did not expose the task");
      if (status < 200 || status >= 300)
        return branch(
            "providerRejected", TaskPages.httpFailure(status), "Todoist rejected the request");
      byte[] body;
      try {
        body = response.readBoundedBody(client.byteLimit());
      } catch (BodyTooLargeException oversized) {
        throw oversized;
      } catch (IOException interrupted) {
        return retry(FailureKind.PROTOCOL, Duration.ZERO);
      }
      String text = new String(body, StandardCharsets.UTF_8);
      if (text.contains(token))
        return branch(
            "invalidResponse", FailureKind.PROTOCOL, "Todoist returned credential material");
      try {
        JsonNode wire = TodoistClient.JSON.readTree(text);
        return QueryAttempt.branch(
            successBranch, project.apply(input, wire), Receipt.empty(), null);
      } catch (IOException | IllegalArgumentException invalid) {
        return branch("invalidResponse", FailureKind.PROTOCOL, "Invalid Todoist task response");
      }
    } catch (TodoistClient.AttemptExpired expired) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    } catch (BodyTooLargeException oversized) {
      return branch(
          "invalidResponse",
          FailureKind.RESPONSE_TOO_LARGE,
          "Todoist response exceeded the configured limit");
    } catch (IOException unavailable) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  private QueryAttempt<O> branch(String branch, FailureKind kind, String message) {
    return QueryAttempt.branch(
        branch, empty.get(), Receipt.empty(), new Failure(kind, "todoist", operation, message));
  }

  private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(
        new Failure(kind, "todoist", operation, "Todoist request failed"), delay);
  }
}
