// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;

final class GetRecordQuery implements Query<GetRecordInput, Record> {
  private final AirtableClient client;
  private final QueryDefinition definition =
      AirtableClient.definition("getRecord", QueryDefinition.class);

  GetRecordQuery(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<Record> invoke(Call call, GetRecordInput input) throws InterruptedException {
    RecordExchange exchange = RecordExchange.send(client, call, input, "GET");
    if (exchange.kind != null) {
      if (exchange.branch.isEmpty()) return retry(exchange.kind, exchange.delay);
      return branch(exchange.branch, exchange.kind, exchange.message, exchange.receipt);
    }
    try {
      return QueryAttempt.branch(
          "found", decodeRecord(exchange.body, input.recordId), exchange.receipt, null);
    } catch (IOException | IllegalArgumentException invalid) {
      return branch(
          "invalidResponse",
          FailureKind.PROTOCOL,
          "Invalid Airtable record response",
          exchange.receipt);
    }
  }

  static Record decodeRecord(byte[] body, String expected) throws IOException {
    Record record = decodeRecord(AirtableClient.JSON.readTree(body));
    if (!record.id.equals(expected))
      throw new IllegalArgumentException("Unexpected Airtable record ID");
    return record;
  }

  static Record decodeRecord(JsonNode wire) {
    Map<String, JsonNode> values = providerFields(wire);
    JsonNode id = values.get("id"),
        created = values.get("createdtime"),
        fields = values.get("fields");
    if (id == null
        || !id.isTextual()
        || !id.textValue().matches("rec[A-Za-z0-9]{14}")
        || created == null
        || !created.isTextual()
        || fields != null && !fields.isNull() && !fields.isObject())
      throw new IllegalArgumentException("Invalid Airtable record");
    Rfc3339NanoTimestamp timestamp = Rfc3339NanoTimestamp.fromWire(created.textValue());
    Map<String, JsonNode> cells = new LinkedHashMap<>();
    if (fields != null)
      fields.fields().forEachRemaining(field -> cells.put(field.getKey(), field.getValue()));
    return new Record(
        id.textValue(),
        Rfc3339NanoTimestamp.fromInstant(timestamp.toOffsetDateTime().toInstant()),
        cells);
  }

  static Map<String, JsonNode> providerFields(JsonNode wire) {
    if (wire == null || !wire.isObject())
      throw new IllegalArgumentException("Invalid Airtable record");
    Map<String, JsonNode> values = new LinkedHashMap<>();
    wire.fields()
        .forEachRemaining(
            field -> values.put(field.getKey().toLowerCase(Locale.ROOT), field.getValue()));
    return values;
  }

  private static QueryAttempt<Record> branch(
      String branch, FailureKind kind, String message, Receipt receipt) {
    return QueryAttempt.branch(
        branch, Record.empty(), receipt, new Failure(kind, "airtable", "getRecord", message));
  }

  private static QueryAttempt<Record> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(
        new Failure(kind, "airtable", "getRecord", "Airtable record request could not complete"),
        delay);
  }
}
