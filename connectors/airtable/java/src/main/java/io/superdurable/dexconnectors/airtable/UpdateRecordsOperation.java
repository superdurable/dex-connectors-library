// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.time.Duration;
import java.util.*;

final class UpdateRecordsOperation implements Mutation<UpdateRecordsInput, UpdatedRecords> {
  private final AirtableClient client;
  private final MutationDefinition definition =
      AirtableClient.definition("updateRecords", MutationDefinition.class);

  UpdateRecordsOperation(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, UpdateRecordsInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<UpdatedRecords> invoke(Call call, UpdateRecordsInput input)
      throws InterruptedException {
    UpdatedRecords empty = new UpdatedRecords(Collections.emptyList(), Collections.emptyList());
    Set<String> ids = new HashSet<>();
    if (!validInput(input, ids))
      return MutationAttempt.branch(
          "defect",
          empty,
          Receipt.empty(),
          failure(FailureKind.VALIDATION, "Invalid Airtable record update"));
    byte[] body;
    try {
      ObjectNode request = AirtableClient.JSON.createObjectNode();
      request.set("records", AirtableClient.JSON.valueToTree(input.records));
      if (input.typecast) request.put("typecast", true);
      body = AirtableClient.JSON.writeValueAsBytes(request);
    } catch (IOException | IllegalArgumentException invalid) {
      return MutationAttempt.branch(
          "defect",
          empty,
          Receipt.empty(),
          failure(FailureKind.LOCAL_DEFECT, "Cannot encode Airtable update"));
    }
    String path = "/v0/" + input.baseId + "/" + RecordExchange.escapeSegment(input.tableIdOrName);
    Receipt receipt =
        Receipt.newBuilder().providerObjectId(input.baseId + "/" + input.tableIdOrName).build();
    RecordExchange exchange =
        RecordExchange.sendTable(client, call, "PATCH", input.baseId, path, receipt, body);
    if (exchange.kind != null) {
      Failure failure = failure(exchange.kind, exchange.message);
      if (exchange.shouldRetryWrite(call)) return MutationAttempt.retry(failure, exchange.delay);
      return MutationAttempt.branch(exchange.branch, empty, exchange.receipt, failure);
    }
    try {
      return MutationAttempt.branch(
          "updated", decodeUpdated(exchange.body, ids), exchange.receipt, null);
    } catch (IOException | IllegalArgumentException invalid) {
      return MutationAttempt.retry(
          failure(FailureKind.PROTOCOL, "Invalid Airtable update confirmation"), Duration.ZERO);
    }
  }

  private static boolean validInput(UpdateRecordsInput input, Set<String> ids) {
    if (input == null
        || input.baseId == null
        || !input.baseId.matches("app[A-Za-z0-9]{14}")
        || !RecordExchange.validIdentifier(input.tableIdOrName)
        || input.records == null
        || input.records.isEmpty()
        || input.records.size() > 10) return false;
    for (RecordUpdate record : input.records) {
      if (record == null
          || record.id == null
          || !record.id.matches("rec[A-Za-z0-9]{14}")
          || !ids.add(record.id)
          || record.fields == null
          || record.fields.isEmpty()
          || record.fields.size() > 500
          || !record.fields.keySet().stream().allMatch(RecordExchange::validIdentifier))
        return false;
    }
    return true;
  }

  private static UpdatedRecords decodeUpdated(byte[] body, Set<String> ids) throws IOException {
    Map<String, JsonNode> wire = GetRecordQuery.providerFields(AirtableClient.JSON.readTree(body));
    JsonNode records = wire.get("records");
    if (records == null || !records.isArray() || records.size() != ids.size())
      throw new IllegalArgumentException("Unexpected updated record count");
    List<Record> updated = new ArrayList<>();
    for (JsonNode node : records) {
      Record record = GetRecordQuery.decodeRecord(node);
      if (!ids.remove(record.id)) throw new IllegalArgumentException("Unexpected updated record");
      updated.add(record);
    }
    return new UpdatedRecords(updated, attachmentWarnings(wire.get("details")));
  }

  private static List<String> attachmentWarnings(JsonNode node) {
    if (node == null || node.isNull()) return Collections.emptyList();
    Map<String, JsonNode> details = GetRecordQuery.providerFields(node);
    JsonNode message = details.get("message"), reasons = details.get("reasons");
    if (message != null && !message.isNull() && !message.isTextual())
      throw new IllegalArgumentException("Invalid update details");
    if (reasons == null || reasons.isNull()) return Collections.emptyList();
    if (!reasons.isArray()) throw new IllegalArgumentException("Invalid attachment warnings");
    Set<String> known = new LinkedHashSet<>();
    for (JsonNode reason : reasons) {
      if (reason.isNull()) continue;
      if (!reason.isTextual()) throw new IllegalArgumentException("Invalid attachment warning");
      if ("attachmentsFailedUploading".equals(reason.textValue())
          || "attachmentUploadRateIsTooHigh".equals(reason.textValue()))
        known.add(reason.textValue());
    }
    return message != null && "partialSuccess".equals(message.textValue())
        ? new ArrayList<>(known)
        : Collections.emptyList();
  }

  private static Failure failure(FailureKind kind, String message) {
    return new Failure(kind, "airtable", "updateRecords", message);
  }
}
