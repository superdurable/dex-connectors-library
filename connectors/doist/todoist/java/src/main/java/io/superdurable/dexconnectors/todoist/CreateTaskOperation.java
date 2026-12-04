// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.UUID;

final class CreateTaskOperation implements Mutation<CreateTaskInput, Task> {
  private final TodoistClient client;
  private final MutationDefinition definition =
      TodoistClient.definition("createTask", MutationDefinition.class);

  CreateTaskOperation(TodoistClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, CreateTaskInput input) {
    try {
      byte[] digest =
          MessageDigest.getInstance("SHA-256")
              .digest(("todoist/createTask/" + id.value()).getBytes(StandardCharsets.UTF_8));
      digest[6] = (byte) ((digest[6] & 15) | 0x50);
      digest[8] = (byte) ((digest[8] & 63) | 0x80);
      ByteBuffer bytes = ByteBuffer.wrap(digest);
      return new UUID(bytes.getLong(), bytes.getLong()).toString();
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException("Required SHA-256 digest unavailable", unavailable);
    }
  }

  @Override
  public MutationAttempt<Task> invoke(Call call, CreateTaskInput input)
      throws InterruptedException {
    byte[] payload = encode(input);
    String key = call.getIdempotencyKey();
    if (payload == null
        || key == null
        || !key.matches("[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"))
      return reject("defect", FailureKind.VALIDATION);
    Fence fence;
    DispatchDecision decision;
    try {
      fence =
          new Fence(
              call,
              Duration.ofSeconds(30),
              Fence.DEFAULT_WRITE_WINDOW_FRACTION,
              call.getMaxSends());
      decision = fence.decide();
    } catch (RuntimeException unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
    if (decision.getKind() == DecisionKind.FAIL_CLOSED)
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    String accepted = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
    if (accepted.isEmpty() && decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
      return uncertain(FailureKind.TRANSPORT);
    long started = System.nanoTime(), deadline = started + Duration.ofSeconds(25).toNanos();
    String token;
    try {
      token = client.token(call);
    } catch (TodoistClient.CredentialFailure invalid) {
      return credentialFailure(fence, decision, accepted, FailureKind.AUTHENTICATION);
    } catch (TodoistClient.CredentialUnavailable unavailable) {
      return credentialFailure(fence, decision, accepted, FailureKind.AVAILABILITY);
    }
    if (!accepted.isEmpty()) return readCreated(accepted, token, true, deadline);
    Reply result;
    try {
      result =
          fence.dispatch(window ->
              exchange(
                  "POST",
                  "/tasks",
                  payload,
                  key,
                  token,
                  Math.min(
                      started + Duration.ofMillis(17500).toNanos(),
                      System.nanoTime() + Duration.between(Instant.now(), window).toNanos())));
    } catch (IOException | RuntimeException unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
    if (result.status >= 200 && result.status < 300) {
      if (result.kind != null) return uncertain(result.kind);
      Task task = null;
      try {
        task = TaskPages.task(result.body, null);
      } catch (IllegalArgumentException incomplete) {
        /* An ID alone can confirm the write by read-back. */
      }
      if (task != null) {
        recordAccepted(fence, task.id);
        return created(task);
      }
      JsonNode id = TaskStatusOperation.field(result.body, "id");
      if (id == null || !id.isTextual() || !TaskPages.validId(id.textValue()))
        return uncertain(FailureKind.PROTOCOL);
      return readCreated(id.textValue(), token, recordAccepted(fence, id.textValue()), deadline);
    }
    if (result.unsent || result.status == 429 || result.status == 503) {
      try {
        fence.recordCanResend();
      } catch (RuntimeException unavailable) {
        return retry(FailureKind.AVAILABILITY, result.delay);
      }
      return retry(result.kind, result.delay);
    }
    if (TaskPages.isRefusalStatus(result.status)) {
      if (decision.getMaximumPriorSends() > 0) return uncertain(result.kind);
      try {
        fence.recordCanResend();
      } catch (RuntimeException unavailable) {
        return retry(FailureKind.AVAILABILITY, Duration.ZERO);
      }
      return reject("providerRejected", result.kind);
    }
    return decision.getMaximumPriorSends() < call.getMaxSends() - 1
        ? retry(result.kind, result.delay)
        : uncertain(result.kind);
  }

  private static MutationAttempt<Task> credentialFailure(
      Fence fence, DispatchDecision decision, String accepted, FailureKind kind) {
    if (!accepted.isEmpty())
      return kind == FailureKind.AUTHENTICATION
          ? uncertain(FailureKind.PROTOCOL)
          : retry(kind, Duration.ZERO);
    if (decision.getKind() == DecisionKind.SEND_ALLOWED && decision.getMaximumPriorSends() == 0) {
      try {
        fence.recordNotSent();
      } catch (RuntimeException unavailable) {
        return retry(FailureKind.AVAILABILITY, Duration.ZERO);
      }
    }
    if (kind != FailureKind.AUTHENTICATION) return retry(kind, Duration.ZERO);
    return decision.getMaximumPriorSends() > 0 ? uncertain(kind) : reject("defect", kind);
  }

  private static boolean recordAccepted(Fence fence, String id) {
    try {
      fence.recordProviderId(id);
      return true;
    } catch (RuntimeException unavailable) {
      return false;
    }
  }

  private MutationAttempt<Task> readCreated(String id, String token, boolean saved, long deadline) {
    Reply read = exchange("GET", "/tasks/" + id, null, null, token, deadline);
    if (read.kind == null) {
      try {
        return created(TaskPages.task(read.body, id));
      } catch (IllegalArgumentException invalid) {
        return uncertain(FailureKind.PROTOCOL);
      }
    }
    return saved && read.transientFailure
        ? retry(read.kind, read.delay)
        : uncertain(FailureKind.PROTOCOL);
  }

  private Reply exchange(
      String method, String path, byte[] payload, String key, String token, long deadline) {
    try (ProviderHttpResponse response =
        client.send(
            method,
            path,
            token,
            deadline,
            payload == null ? null : "application/json",
            payload,
            key)) {
      int status = response.getStatusCode();
      if (status < 200 || status >= 300) {
        boolean transientFailure = status == 408 || status == 429 || status >= 500;
        FailureKind kind =
            status == 429
                ? FailureKind.RATE_LIMIT
                : transientFailure ? FailureKind.AVAILABILITY : TaskPages.httpFailure(status);
        Duration delay =
            transientFailure
                ? ProviderHttp.parseRetryAfter(
                    response.getHeaders().first("Retry-After"), Instant.now())
                : Duration.ZERO;
        return new Reply(status, null, kind, false, transientFailure, delay);
      }
      String body;
      try {
        body = new String(response.readBoundedBody(client.byteLimit()), StandardCharsets.UTF_8);
      } catch (BodyTooLargeException large) {
        return new Reply(status, null, FailureKind.RESPONSE_TOO_LARGE, false, false, Duration.ZERO);
      } catch (IOException interrupted) {
        return new Reply(status, null, FailureKind.PROTOCOL, false, true, Duration.ZERO);
      }
      if (!body.contains(token)) {
        try {
          JsonNode wire = TodoistClient.JSON.readTree(body);
          if (wire != null && wire.isObject())
            return new Reply(status, wire, null, false, false, Duration.ZERO);
        } catch (IOException malformed) {
          /* The accepted response carries no usable task ID. */
        }
      }
      return new Reply(status, null, FailureKind.PROTOCOL, false, false, Duration.ZERO);
    } catch (TodoistClient.AttemptExpired expired) {
      return new Reply(0, null, FailureKind.AVAILABILITY, true, true, Duration.ZERO);
    } catch (AddressRefusalException refused) {
      return new Reply(0, null, FailureKind.TRANSPORT, true, true, Duration.ZERO);
    } catch (IOException failed) {
      boolean unsent =
          failed instanceof ProviderTransportException
              && ((ProviderTransportException) failed).isProvablyNotSent();
      return new Reply(0, null, FailureKind.TRANSPORT, unsent, true, Duration.ZERO);
    }
  }

  private static final class Reply {
    final int status;
    final JsonNode body;
    final FailureKind kind;
    final boolean unsent, transientFailure;
    final Duration delay;

    Reply(
        int status,
        JsonNode body,
        FailureKind kind,
        boolean unsent,
        boolean transientFailure,
        Duration delay) {
      this.status = status;
      this.body = body;
      this.kind = kind;
      this.unsent = unsent;
      this.transientFailure = transientFailure;
      this.delay = delay;
    }
  }

  static byte[] encode(CreateTaskInput input) {
    if (input == null
        || input.content.length() + (long) input.description.length() > 1 << 20
        || input.content.matches("\\p{IsWhite_Space}*")
        || !StandardCharsets.UTF_8.newEncoder().canEncode(input.content)
        || !StandardCharsets.UTF_8.newEncoder().canEncode(input.description)
        || !input.projectId.isEmpty() && !TaskPages.validId(input.projectId)) return null;
    ObjectNode fields = TodoistClient.JSON.createObjectNode().put("content", input.content);
    if (!input.description.isEmpty()) fields.put("description", input.description);
    if (!input.projectId.isEmpty()) fields.put("project_id", input.projectId);
    byte[] encoded = GoCompatibleJson.encode(fields);
    return encoded.length <= 1 << 20 ? encoded : null;
  }

  private static MutationAttempt<Task> created(Task task) {
    return MutationAttempt.branch("created", task, Receipt.empty(), null);
  }

  private static MutationAttempt<Task> reject(String branch, FailureKind kind) {
    return MutationAttempt.branch(
        branch,
        Task.empty(),
        Receipt.empty(),
        new Failure(kind, "todoist", "createTask", "Todoist task creation was rejected"));
  }

  private static MutationAttempt<Task> retry(FailureKind kind, Duration delay) {
    return MutationAttempt.retry(
        new Failure(
            kind, "todoist", "createTask", "Another attempt is required to confirm task creation"),
        delay);
  }

  private static MutationAttempt<Task> uncertain(FailureKind kind) {
    return MutationAttempt.uncertain(
        Task.empty(),
        new Failure(kind, "todoist", "createTask", "Todoist task creation could not be confirmed"),
        Receipt.empty());
  }
}
