// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.io.IOException;

final class ReopenTaskOperation extends TaskStatusOperation<ReopenTaskInput, ReopenedTask> {
  ReopenTaskOperation(TodoistClient client) {
    super(client, "reopenTask", input -> input.taskId, ReopenedTask::new);
  }

  @Override
  ProviderHttpResponse send(Call call, String id, String token, long deadline) throws IOException {
    return client.send(
        "POST", "/tasks/" + id + "/reopen", token, deadline, "application/json", null);
  }

  @Override
  MutationAttempt<ReopenedTask> acknowledge(Call call, String id, String body) {
    return success("reopened", id, Receipt.empty());
  }
}
