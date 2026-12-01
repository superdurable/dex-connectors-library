// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.time.Duration;

final class DeleteFileSearchStoreOperation
    implements Mutation<DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput> {
  private final GeminiClient client;
  private final MutationDefinition definition =
      GeminiClient.definition("deleteFileSearchStore", MutationDefinition.class);

  DeleteFileSearchStoreOperation(GeminiClient client) {
    this.client = client;
    definition.validate();
  }

  public MutationDefinition definition() {
    return definition;
  }

  public String idempotencyKey(CallId id, DeleteFileSearchStoreInput input) {
    return id.value();
  }

  public MutationAttempt<DeleteFileSearchStoreOutput> invoke(
      Call call, DeleteFileSearchStoreInput input) throws InterruptedException {
    if (input == null || !FileSearchQuery.NAME.matcher(input.name).matches())
      return branch("defect", FailureKind.VALIDATION, "Invalid store name");
    StoreExchange result =
        StoreExchange.send(
            client,
            call,
            "DELETE",
            "/" + input.name + (input.force ? "?force=true" : ""),
            null,
            null);
    if (result.failure != null) {
      if (result.failure == FailureKind.AUTHENTICATION)
        return branch("defect", result.failure, "Gemini credentials unavailable");
      return retry(result.failure, "Gemini delete failed");
    }
    if (result.status == 200 || result.status == 204) {
      if (result.body.length > 0) {
        try {
          JsonNode value = GeminiClient.JSON.readTree(result.body);
          if (result.status == 204 || value == null || !value.isObject() || value.has("error"))
            return retry(FailureKind.PROTOCOL, "Invalid Gemini deletion confirmation");
        } catch (IOException invalid) {
          return retry(FailureKind.PROTOCOL, "Invalid Gemini deletion response");
        }
      }
    } else if (result.confirmsRefusal()) {
      if (result.status != 404)
        return branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, "Gemini refused deletion");
    } else {
      return retry(FailureKind.AVAILABILITY, "Gemini deletion is unconfirmed");
    }
    return MutationAttempt.branch(
        "deleted",
        new DeleteFileSearchStoreOutput(input.name),
        StoreExchange.receipt(call, input.name),
        null);
  }

  private static MutationAttempt<DeleteFileSearchStoreOutput> branch(
      String id, FailureKind kind, String message) {
    return MutationAttempt.branch(
        id,
        new DeleteFileSearchStoreOutput(""),
        Receipt.empty(),
        StoreExchange.problem(kind, message));
  }

  private static MutationAttempt<DeleteFileSearchStoreOutput> retry(
      FailureKind kind, String message) {
    return MutationAttempt.retry(StoreExchange.problem(kind, message), Duration.ZERO);
  }
}
