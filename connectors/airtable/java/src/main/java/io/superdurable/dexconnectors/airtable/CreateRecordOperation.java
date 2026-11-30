// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.time.Duration;

final class CreateRecordOperation implements Mutation<CreateRecordInput, Record> {
  private final AirtableClient client;
  private final MutationDefinition definition =
      AirtableClient.definition("createRecord", MutationDefinition.class);

  CreateRecordOperation(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, CreateRecordInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<Record> invoke(Call call, CreateRecordInput input)
      throws InterruptedException {
    if (input == null
        || input.baseId == null
        || !input.baseId.matches("app[A-Za-z0-9]{14}")
        || !RecordExchange.validIdentifier(input.tableIdOrName)
        || input.fields == null
        || input.fields.isEmpty()
        || input.fields.size() > 500
        || !input.fields.keySet().stream().allMatch(RecordExchange::validIdentifier))
      return defect(FailureKind.VALIDATION, "Invalid Airtable creation fields");
    byte[] body;
    try {
      ObjectNode json = AirtableClient.JSON.createObjectNode();
      json.set("fields", AirtableClient.JSON.valueToTree(input.fields));
      if (input.typecast) json.put("typecast", true);
      body = AirtableClient.JSON.writeValueAsBytes(json);
    } catch (IOException | IllegalArgumentException invalid) {
      return defect(FailureKind.LOCAL_DEFECT, "Cannot encode Airtable creation");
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
      return defect(FailureKind.LOCAL_DEFECT, "Invalid Airtable create checkpoint");
    }
    DispatchDecision decision = fence.decide();
    if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry();
    String id = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
    String path = "/v0/" + input.baseId + "/" + RecordExchange.escapeSegment(input.tableIdOrName);
    if (!id.isEmpty()) {
      RecordExchange read =
          RecordExchange.sendTable(
              client,
              call,
              "GET",
              input.baseId,
              path + "/" + RecordExchange.escapeSegment(id),
              receipt(id),
              null);
      if (read.kind == null) {
        try {
          return created(GetRecordQuery.decodeRecord(read.body, id));
        } catch (IOException | IllegalArgumentException invalid) {
          return MutationAttempt.retry(
              failure(FailureKind.PROTOCOL, "Invalid Airtable read-back"), Duration.ZERO);
        }
      }
      if (!read.branch.equals("notFound"))
        return MutationAttempt.retry(failure(read.kind, read.message), read.delay);
    }
    if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
      return MutationAttempt.uncertain(
          Record.empty(),
          failure(FailureKind.TRANSPORT, "Earlier Airtable creation cannot be confirmed"),
          receipt(id));
    RecordExchange write;
    try {
      write =
          fence.dispatch(
              deadline ->
                  RecordExchange.sendBefore(
                      client, call, "POST", input.baseId, path, Receipt.empty(), body, deadline));
    } catch (IOException
        | CheckpointException
        | DispatchNotAllowedException
        | InsufficientAttemptTimeException unavailable) {
      return checkpointRetry();
    }
    Failure problem;
    if (write.kind == null) {
      try {
        Record record = GetRecordQuery.decodeRecord(AirtableClient.JSON.readTree(write.body));
        try {
          fence.recordProviderId(record.id);
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
          /* The response confirms this creation. */
        }
        return created(record);
      } catch (IOException | IllegalArgumentException invalid) {
        problem = failure(FailureKind.PROTOCOL, "Invalid Airtable create confirmation");
      }
    } else {
      problem = failure(write.kind, write.message);
      if (write.canResend
          || decision.getMaximumPriorSends() == 0
              && ("defect".equals(write.branch) || write.hasDefiniteRefusal())) {
        try {
          fence.recordCanResend();
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
          return checkpointRetry();
        }
        if (write.canResend) return MutationAttempt.retry(problem, write.delay);
        return MutationAttempt.branch(
            "defect".equals(write.branch) ? "defect" : "providerRejected",
            Record.empty(),
            write.receipt,
            problem);
      }
    }
    return decision.getMaximumPriorSends() + 1 >= call.getMaxSends()
        ? MutationAttempt.uncertain(Record.empty(), problem, write.receipt)
        : MutationAttempt.retry(problem, Duration.ZERO);
  }

  private static MutationAttempt<Record> checkpointRetry() {
    return MutationAttempt.retry(
        failure(FailureKind.AVAILABILITY, "Airtable create checkpoint unavailable"), Duration.ZERO);
  }

  private static MutationAttempt<Record> defect(FailureKind kind, String message) {
    return MutationAttempt.branch(
        "defect", Record.empty(), Receipt.empty(), failure(kind, message));
  }

  private static MutationAttempt<Record> created(Record record) {
    return MutationAttempt.branch("created", record, receipt(record.id), null);
  }

  private static Receipt receipt(String id) {
    return Receipt.newBuilder().providerObjectId(id).build();
  }

  private static Failure failure(FailureKind kind, String message) {
    return new Failure(kind, "airtable", "createRecord", message);
  }
}
