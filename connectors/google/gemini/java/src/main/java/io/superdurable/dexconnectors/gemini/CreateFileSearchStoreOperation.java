// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class CreateFileSearchStoreOperation
    implements Mutation<CreateFileSearchStoreInput, FileSearchStore> {
  private final GeminiClient client;
  private final MutationDefinition definition =
      GeminiClient.definition("createFileSearchStore", MutationDefinition.class);

  CreateFileSearchStoreOperation(GeminiClient client) {
    this.client = client;
    definition.validate();
  }

  public MutationDefinition definition() {
    return definition;
  }

  public String idempotencyKey(CallId id, CreateFileSearchStoreInput input) {
    return id.value();
  }

  public MutationAttempt<FileSearchStore> invoke(Call call, CreateFileSearchStoreInput input)
      throws InterruptedException {
    if (input == null
        || input.displayName.isEmpty()
        || input.displayName.getBytes(StandardCharsets.UTF_8).length > 512
        || input.displayName.contains("\r")
        || input.displayName.contains("\n")
        || (!input.embeddingModel.isEmpty() && !input.embeddingModel.startsWith("models/")))
      return branch("defect", FailureKind.VALIDATION, "Invalid Gemini creation settings");
    byte[] body;
    try {
      body = GeminiClient.JSON.writeValueAsBytes(input);
    } catch (IOException invalid) {
      return branch("defect", FailureKind.LOCAL_DEFECT, "Cannot encode Gemini store creation");
    }
    Fence fence;
    try {
      fence =
          new Fence(
              call,
              definition.getStepDefaults().getExecuteMethodTimeout(),
              Fence.DEFAULT_WRITE_WINDOW_FRACTION,
              call.getMaxSends());
    } catch (IllegalArgumentException invalid) {
      return branch("defect", FailureKind.LOCAL_DEFECT, "Invalid creation checkpoint");
    }
    DispatchDecision decision = fence.decide();
    if (decision.getKind() == DecisionKind.FAIL_CLOSED)
      return retry(FailureKind.TRANSPORT, "Store dispatch checkpoint unavailable");
    int prior = decision.getMaximumPriorSends();
    String id = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
    boolean atCap = decision.getKind() == DecisionKind.READ_BACK_REQUIRED;
    if (decision.getKind() != DecisionKind.SEND_ALLOWED
        && FileSearchQuery.NAME.matcher(id).matches()) return readBack(call, id, atCap);
    if (atCap)
      return unknown(FailureKind.AVAILABILITY, "Earlier Gemini creation is unconfirmed", true);
    StoreExchange write;
    try {
      write =
          fence.dispatch(
              deadline ->
                  StoreExchange.send(client, call, "POST", "/fileSearchStores", body, deadline));
    } catch (IOException
        | CheckpointException
        | DispatchNotAllowedException
        | InsufficientAttemptTimeException unavailable) {
      return checkpointRetry();
    }
    boolean exhausted = prior + 1 >= call.getMaxSends();
    boolean refused = prior == 0 && write.confirmsRefusal();
    if (write.notSent || refused || write.status == 429 || write.status == 503) {
      try {
        fence.recordCanResend();
      } catch (CheckpointException | DispatchNotAllowedException unavailable) {
        return checkpointRetry();
      }
      if (write.status == 429 || write.status == 503)
        return retry(
            write.status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
            "Gemini temporarily refused creation");
      if (refused)
        return branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, "Gemini refused store creation");
      if (prior == 0 && write.failure == FailureKind.AUTHENTICATION)
        return branch("defect", write.failure, "Gemini credentials unavailable");
      return retry(write.failure, "Gemini creation was not dispatched");
    }
    if (write.failure != null)
      return unknown(write.failure, "Gemini creation could not be confirmed", exhausted);
    if (write.status < 200 || write.status >= 300)
      return unknown(FailureKind.AVAILABILITY, "Gemini creation is unconfirmed", exhausted);
    FileSearchStore store;
    try {
      store = parse(write);
    } catch (IOException invalid) {
      return unknown(FailureKind.PROTOCOL, "Invalid Gemini creation response", exhausted);
    }
    try {
      fence.recordProviderId(store.name);
    } catch (CheckpointException | DispatchNotAllowedException unavailable) {
      /* The provider response confirms creation. */
    }
    return created(call, store);
  }

  private MutationAttempt<FileSearchStore> readBack(Call call, String id, boolean exhausted)
      throws InterruptedException {
    StoreExchange read = StoreExchange.send(client, call, "GET", "/" + id, null, null);
    if (read.failure != null)
      return unknown(
          exhausted ? FailureKind.AVAILABILITY : read.failure,
          "Gemini store read-back failed",
          exhausted);
    if (read.status != 200)
      return unknown(
          read.status == 404 ? FailureKind.NOT_FOUND : FailureKind.AVAILABILITY,
          "Gemini store not confirmed",
          exhausted);
    try {
      FileSearchStore store = parse(read);
      if (id.equals(store.name)) return created(call, store);
    } catch (IOException invalid) {
      return unknown(FailureKind.PROTOCOL, "Invalid Gemini store read-back", exhausted);
    }
    return unknown(FailureKind.PROTOCOL, "Unexpected Gemini store identity", exhausted);
  }

  private static FileSearchStore parse(StoreExchange response) throws IOException {
    com.fasterxml.jackson.databind.JsonNode value = GeminiClient.JSON.readTree(response.body);
    if (value == null || !value.isObject()) throw new IOException("Expected a store object");
    return FileSearchQuery.store(value);
  }

  private static MutationAttempt<FileSearchStore> created(Call call, FileSearchStore store) {
    return MutationAttempt.branch("created", store, StoreExchange.receipt(call, store.name), null);
  }

  private static MutationAttempt<FileSearchStore> retry(FailureKind kind, String message) {
    return MutationAttempt.retry(StoreExchange.problem(kind, message), Duration.ZERO);
  }

  private static MutationAttempt<FileSearchStore> checkpointRetry() {
    return retry(FailureKind.AVAILABILITY, "Gemini resend checkpoint unavailable");
  }

  private static MutationAttempt<FileSearchStore> branch(
      String id, FailureKind kind, String message) {
    return MutationAttempt.branch(
        id,
        new FileSearchStore("", "", "", ""),
        Receipt.empty(),
        StoreExchange.problem(kind, message));
  }

  private static MutationAttempt<FileSearchStore> unknown(
      FailureKind kind, String message, boolean exhausted) {
    return exhausted
        ? MutationAttempt.uncertain(
            new FileSearchStore("", "", "", ""),
            StoreExchange.problem(kind, message),
            Receipt.empty())
        : retry(kind, message);
  }
}
