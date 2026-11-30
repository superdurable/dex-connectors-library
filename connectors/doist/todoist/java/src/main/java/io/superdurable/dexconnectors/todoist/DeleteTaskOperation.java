// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.time.*;

final class DeleteTaskOperation implements Mutation<DeleteTaskInput, DeleteTaskOutcome> {
  private final TodoistClient client;
  private final MutationDefinition definition;

  DeleteTaskOperation(TodoistClient client) {
    this.client = client;
    this.definition = TodoistClient.definition("deleteTask", MutationDefinition.class);
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, DeleteTaskInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<DeleteTaskOutcome> invoke(Call call, DeleteTaskInput input)
      throws InterruptedException {
    String path = input == null ? null : TaskPages.taskPath(input.taskId);
    if (path == null) return reject("defect", FailureKind.VALIDATION);
    long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
    try (ProviderHttpResponse response =
        client.send("DELETE", path, client.token(call), deadline)) {
      int status = response.getStatusCode();
      DeleteTaskOutcome value = new DeleteTaskOutcome(input.taskId);
      if (status >= 200 && status < 300)
        return MutationAttempt.branch("deleted", value, Receipt.empty(), null);
      if (status == 404)
        return MutationAttempt.branch(
            "alreadyAbsent", value, Receipt.empty(), failure(FailureKind.NOT_FOUND));
      if (status == 429 || status == 408 || status >= 500)
        return retry(
            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
            ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now()));
      switch (status) {
        case 400:
        case 401:
        case 403:
        case 411:
        case 413:
        case 414:
        case 415:
        case 422:
          return reject("providerRejected", TaskPages.httpFailure(status));
        default:
          return retry(TaskPages.httpFailure(status), Duration.ZERO);
      }
    } catch (TodoistClient.CredentialFailure invalid) {
      return reject("defect", FailureKind.AUTHENTICATION);
    } catch (TodoistClient.CredentialUnavailable | TodoistClient.AttemptExpired unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    } catch (IOException unavailable) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  private Failure failure(FailureKind kind) {
    return new Failure(
        kind,
        "todoist",
        "deleteTask",
        "Todoist task deletion did not return a successful acknowledgment");
  }

  private MutationAttempt<DeleteTaskOutcome> reject(String branch, FailureKind kind) {
    return MutationAttempt.branch(
        branch, new DeleteTaskOutcome(""), Receipt.empty(), failure(kind));
  }

  private MutationAttempt<DeleteTaskOutcome> retry(FailureKind kind, Duration delay) {
    return MutationAttempt.retry(failure(kind), delay);
  }
}
