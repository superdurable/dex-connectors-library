// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.regex.Pattern;

final class UpdateTaskContentOperation implements Mutation<UpdateTaskContentInput, Task> {
  private static final Pattern BLANK_TITLE = Pattern.compile("\\p{IsWhite_Space}*");
  private final TodoistClient client;
  private final MutationDefinition definition =
      TodoistClient.definition("updateTaskContent", MutationDefinition.class);

  UpdateTaskContentOperation(TodoistClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, UpdateTaskContentInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<Task> invoke(Call call, UpdateTaskContentInput input)
      throws InterruptedException {
    String path = input == null ? null : TaskPages.taskPath(input.taskId);
    byte[] payload = path == null ? null : encode(input);
    if (payload == null) return reject("defect", FailureKind.VALIDATION);
    long started = System.nanoTime();
    try {
      String token = client.token(call);
      FailureKind unconfirmed = FailureKind.PROTOCOL;
      try (ProviderHttpResponse response =
          client.send(
              "POST",
              path,
              token,
              started + Duration.ofMillis(17500).toNanos(),
              "application/json",
              payload)) {
        if (response.getStatusCode() < 200 || response.getStatusCode() >= 300)
          return httpFailure(response, false);
        try {
          Task task = decode(input.taskId, response, token);
          if (input.matches(task)) return updated(task);
        } catch (BodyTooLargeException oversized) {
          unconfirmed = FailureKind.RESPONSE_TOO_LARGE;
        } catch (IOException | IllegalArgumentException invalid) {
          unconfirmed = FailureKind.PROTOCOL;
        }
      }
      try (ProviderHttpResponse response =
          client.send("GET", path, token, started + Duration.ofSeconds(25).toNanos())) {
        if (response.getStatusCode() < 200 || response.getStatusCode() >= 300)
          return httpFailure(response, true);
        try {
          Task task = decode(input.taskId, response, token);
          return input.matches(task) ? updated(task) : retry(unconfirmed, Duration.ZERO);
        } catch (BodyTooLargeException oversized) {
          return retry(FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
        } catch (IOException | IllegalArgumentException invalid) {
          return retry(FailureKind.PROTOCOL, Duration.ZERO);
        }
      }
    } catch (TodoistClient.CredentialFailure invalid) {
      return reject("defect", FailureKind.AUTHENTICATION);
    } catch (TodoistClient.CredentialUnavailable | TodoistClient.AttemptExpired unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    } catch (IOException unavailable) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  static byte[] encode(UpdateTaskContentInput input) {
    if (input.content == null && input.description == null) return null;
    ObjectNode fields = TodoistClient.JSON.createObjectNode();
    if (input.content != null) {
      if (input.content.length() > 1 << 20
          || BLANK_TITLE.matcher(input.content).matches()
          || !StandardCharsets.UTF_8.newEncoder().canEncode(input.content)) return null;
      fields.put("content", input.content);
    }
    if (input.description != null) {
      if (input.description.length() > 1 << 20
          || !StandardCharsets.UTF_8.newEncoder().canEncode(input.description)) return null;
      fields.put("description", input.description);
    }
    byte[] bytes = io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson.encode(fields);
    return bytes.length <= 1 << 20 ? bytes : null;
  }

  private Task decode(String id, ProviderHttpResponse response, String token) throws IOException {
    String body = new String(response.readBoundedBody(client.byteLimit()), StandardCharsets.UTF_8);
    if (body.contains(token))
      throw new IllegalArgumentException("Todoist returned credential material");
    return TaskPages.task(TodoistClient.JSON.readTree(body), id);
  }

  private MutationAttempt<Task> httpFailure(ProviderHttpResponse response, boolean readBack) {
    int status = response.getStatusCode();
    if (status == 429 || status == 408 || status >= 500)
      return retry(
          status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now()));
    FailureKind kind = TaskPages.httpFailure(status);
    if (!readBack && TaskPages.isRefusalStatus(status))
      return reject(status == 404 ? "notFound" : "providerRejected", kind);
    return retry(kind, Duration.ZERO);
  }

  private MutationAttempt<Task> updated(Task task) {
    return MutationAttempt.branch("updated", task, Receipt.empty(), null);
  }

  private MutationAttempt<Task> reject(String branch, FailureKind kind) {
    return MutationAttempt.branch(
        branch,
        Task.empty(),
        Receipt.empty(),
        new Failure(
            kind, "todoist", "updateTaskContent", "The requested task update was rejected"));
  }

  private MutationAttempt<Task> retry(FailureKind kind, Duration delay) {
    return MutationAttempt.retry(
        new Failure(
            kind, "todoist", "updateTaskContent", "Todoist could not confirm the specified fields"),
        delay);
  }
}
