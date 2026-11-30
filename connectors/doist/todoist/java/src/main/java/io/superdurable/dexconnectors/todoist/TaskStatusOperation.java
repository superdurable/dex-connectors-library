// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.function.Function;

abstract class TaskStatusOperation<I, O> implements Mutation<I, O> {
  final TodoistClient client;
  private final String operation;
  private final MutationDefinition definition;
  private final Function<I, String> taskId;
  private final Function<String, O> output;

  TaskStatusOperation(
      TodoistClient client,
      String operation,
      Function<I, String> taskId,
      Function<String, O> output) {
    this.client = client;
    this.operation = operation;
    this.taskId = taskId;
    this.output = output;
    definition = TodoistClient.definition(operation, MutationDefinition.class);
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, I input) {
    return id.value();
  }

  abstract ProviderHttpResponse send(Call call, String id, String token, long deadline)
      throws IOException;

  abstract MutationAttempt<O> acknowledge(Call call, String id, String body) throws IOException;

  @Override
  public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
    String id = input == null ? null : taskId.apply(input);
    if (!TaskPages.validId(id)) return reject("defect", FailureKind.VALIDATION);
    long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
    try {
      String token = client.token(call);
      try (ProviderHttpResponse response = send(call, id, token, deadline)) {
        int status = response.getStatusCode();
        if (status == 429 || status == 408 || status >= 500)
          return retry(
              status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
              ProviderHttp.parseRetryAfter(
                  response.getHeaders().first("Retry-After"), Instant.now()));
        if (status < 200 || status >= 300) {
          FailureKind kind = TaskPages.httpFailure(status);
          if (TaskPages.isRefusalStatus(status) && confirmedRefusal(response))
            return reject(status == 404 ? "notFound" : "providerRejected", kind);
          return retry(kind, Duration.ZERO);
        }
        try {
          String body =
              new String(response.readBoundedBody(client.byteLimit()), StandardCharsets.UTF_8);
          if (body.contains(token)) return retry(FailureKind.PROTOCOL, Duration.ZERO);
          return acknowledge(call, id, body);
        } catch (BodyTooLargeException large) {
          return retry(FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
        } catch (IOException | IllegalArgumentException invalid) {
          return retry(FailureKind.PROTOCOL, Duration.ZERO);
        }
      }
    } catch (TodoistClient.CredentialFailure invalid) {
      return reject("defect", FailureKind.AUTHENTICATION);
    } catch (TodoistClient.CredentialUnavailable | TodoistClient.AttemptExpired unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    } catch (IOException failed) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  final MutationAttempt<O> success(String branch, String id, Receipt receipt) {
    return MutationAttempt.branch(branch, output.apply(id), receipt, null);
  }

  final MutationAttempt<O> retry(FailureKind kind, Duration delay) {
    return MutationAttempt.retry(
        new Failure(
            kind, "todoist", operation, "Todoist did not confirm the requested task status"),
        delay);
  }

  final MutationAttempt<O> reject(String branch, FailureKind kind) {
    return MutationAttempt.branch(
        branch,
        output.apply(""),
        Receipt.empty(),
        new Failure(
            kind,
            "todoist",
            operation,
            branch.equals("defect")
                ? "Invalid task ID or Todoist credentials"
                : "Todoist rejected the task status change"));
  }

  private static boolean confirmedRefusal(ProviderHttpResponse response) {
    try {
      JsonNode wire =
          TodoistClient.JSON.readTree(
              new String(
                  response.readBoundedBody(ProviderHttp.MAX_ERROR_BODY_BYTES),
                  StandardCharsets.UTF_8));
      String error = text(wire, "error"), code = text(wire, "error_code"), id = text(wire, "id");
      return id.isEmpty() && (!error.isEmpty() || !code.isEmpty());
    } catch (IOException | IllegalArgumentException invalid) {
      return false;
    }
  }

  static JsonNode field(JsonNode wire, String key) {
    if (wire == null || !wire.isObject())
      throw new IllegalArgumentException("Invalid Todoist response");
    JsonNode result = null;
    for (java.util.Iterator<java.util.Map.Entry<String, JsonNode>> it = wire.fields();
        it.hasNext(); ) {
      java.util.Map.Entry<String, JsonNode> entry = it.next();
      if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
    }
    return result;
  }

  static String text(JsonNode wire, String key) {
    JsonNode field = field(wire, key);
    if (field == null || field.isNull()) return "";
    if (!field.isTextual()) throw new IllegalArgumentException("Invalid Todoist response field");
    return field.textValue();
  }
}
