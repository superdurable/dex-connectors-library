// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.time.Duration;
import java.util.*;

final class UpsertRecordsOperation implements Mutation<UpsertRecordsInput, UpsertedRecords> {
  private final AirtableClient client;
  private final MutationDefinition definition =
      AirtableClient.definition("upsertRecords", MutationDefinition.class);

  UpsertRecordsOperation(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, UpsertRecordsInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<UpsertedRecords> invoke(Call call, UpsertRecordsInput input)
      throws InterruptedException {
    UpsertedRecords empty =
        new UpsertedRecords(
            Collections.emptyList(),
            Collections.emptyList(),
            Collections.emptyList(),
            Collections.emptyList());
    if (!validInput(input))
      return MutationAttempt.branch(
          "defect",
          empty,
          Receipt.empty(),
          failure(FailureKind.VALIDATION, "Invalid Airtable upsert"));
    byte[] body;
    try {
      ObjectNode request = AirtableClient.JSON.createObjectNode();
      request
          .putObject("performUpsert")
          .set("fieldsToMergeOn", AirtableClient.JSON.valueToTree(input.fieldsToMergeOn));
      request.set("records", AirtableClient.JSON.valueToTree(input.records));
      if (input.typecast) request.put("typecast", true);
      body = AirtableClient.JSON.writeValueAsBytes(request);
    } catch (IOException | IllegalArgumentException invalid) {
      return MutationAttempt.branch(
          "defect",
          empty,
          Receipt.empty(),
          failure(FailureKind.LOCAL_DEFECT, "Cannot encode Airtable upsert"));
    }
    String path = "/v0/" + input.baseId + "/" + RecordExchange.escapeSegment(input.tableIdOrName);
    Receipt receipt =
        Receipt.newBuilder().providerObjectId(input.baseId + "/" + input.tableIdOrName).build();
    RecordExchange exchange =
        RecordExchange.sendTable(client, call, "PATCH", input.baseId, path, receipt, body);
    if (exchange.kind != null) {
      Failure failure = failure(exchange.kind, exchange.message);
      if (exchange.shouldRetryWrite(call)) return MutationAttempt.retry(failure, exchange.delay);
      return MutationAttempt.branch(
          "notFound".equals(exchange.branch) ? "providerRejected" : exchange.branch,
          empty,
          exchange.receipt,
          failure);
    }
    try {
      return MutationAttempt.branch(
          "upserted", decodeUpserted(exchange.body, input.records.size()), exchange.receipt, null);
    } catch (IOException | IllegalArgumentException invalid) {
      return MutationAttempt.retry(
          failure(FailureKind.PROTOCOL, "Invalid Airtable upsert confirmation"), Duration.ZERO);
    }
  }

  private static boolean validInput(UpsertRecordsInput input) {
    if (input == null
        || input.baseId == null
        || !input.baseId.matches("app[A-Za-z0-9]{14}")
        || !RecordExchange.validIdentifier(input.tableIdOrName)
        || input.fieldsToMergeOn == null
        || input.fieldsToMergeOn.isEmpty()
        || input.fieldsToMergeOn.size() > 3
        || new HashSet<>(input.fieldsToMergeOn).size() != input.fieldsToMergeOn.size()
        || !input.fieldsToMergeOn.stream().allMatch(RecordExchange::validIdentifier)
        || input.records == null
        || input.records.isEmpty()
        || input.records.size() > 10) return false;
    Set<List<String>> keys = new HashSet<>();
    for (RecordUpsert record : input.records) {
      if (record == null
          || record.fields == null
          || record.fields.isEmpty()
          || record.fields.size() > 500
          || !record.fields.keySet().stream().allMatch(RecordExchange::validIdentifier))
        return false;
      List<String> key = new ArrayList<>();
      for (String name : input.fieldsToMergeOn) {
        JsonNode value = record.fields.get(name);
        if (value == null || value.isNull()) return false;
        key.add(value.toString());
      }
      if (!keys.add(key)) return false;
    }
    return true;
  }

  private static UpsertedRecords decodeUpserted(byte[] body, int count) throws IOException {
    Map<String, JsonNode> wire = GetRecordQuery.providerFields(AirtableClient.JSON.readTree(body));
    JsonNode rows = wire.get("records");
    if (rows == null || !rows.isArray() || rows.size() != count)
      throw new IllegalArgumentException("Unexpected upsert record count");
    List<Record> records = new ArrayList<>();
    Set<String> written = new HashSet<>();
    for (JsonNode row : rows) {
      Record record = GetRecordQuery.decodeRecord(row);
      records.add(record);
      written.add(record.id);
    }
    List<String> created = confirmedIds(wire.get("createdrecords"), written);
    List<String> updated = confirmedIds(wire.get("updatedrecords"), written);
    if (!Collections.disjoint(created, updated))
      throw new IllegalArgumentException("Overlapping upsert outcomes");
    return new UpsertedRecords(
        records, created, updated, UpdateRecordsOperation.attachmentWarnings(wire.get("details")));
  }

  private static List<String> confirmedIds(JsonNode rows, Set<String> written) {
    if (rows == null || !rows.isArray())
      throw new IllegalArgumentException("Missing upsert outcomes");
    List<String> ids = new ArrayList<>();
    for (JsonNode id : rows) {
      if (!id.isTextual() || !written.contains(id.textValue()))
        throw new IllegalArgumentException("Unknown upsert outcome");
      ids.add(id.textValue());
    }
    return ids;
  }

  private static Failure failure(FailureKind kind, String message) {
    return new Failure(kind, "airtable", "upsertRecords", message);
  }
}
