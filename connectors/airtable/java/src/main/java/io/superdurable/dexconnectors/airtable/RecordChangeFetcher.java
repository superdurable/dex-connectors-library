// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.io.IOException;
import java.time.*;
import java.time.format.*;
import java.util.*;

final class RecordChangeFetcher {
  private static final DateTimeFormatter FORMULA_TIME =
      new DateTimeFormatterBuilder().appendInstant(3).toFormatter();
  private static final DateTimeFormatter EVENT_TIME =
      DateTimeFormatter.ofPattern("uuuuMMdd'T'HHmmssSSSSSSSSS'Z'", Locale.ROOT)
          .withZone(ZoneOffset.UTC);
  private final AirtableClient client;
  private final RecordChangedTriggerConfiguration config;
  private final Call call;
  private String fieldName = "";

  RecordChangeFetcher(
      AirtableClient client, ConnectionRef connection, RecordChangedTriggerConfiguration config) {
    this.client = client;
    this.config = config;
    this.call =
        TriggerCredentialCalls.newTriggerCredentialCall(
            connection, new TriggerRef("airtable", "recordChanged"));
  }

  Page fetch(TriggerContext context, String token) throws IOException, InterruptedException {
    RecordChangeCursor position =
        token == null
            ? new RecordChangeCursor(config.fieldId)
            : RecordChangeCursor.decode(token, config.fieldId);
    if (fieldName.isEmpty()) resolveFieldName(context);
    boolean seed = token == null, restarted = false;
    Instant since = position.offset.isEmpty() ? position.filterSince() : position.scanSince;
    for (int scanned = 0; scanned < 20; scanned++) {
      ObjectNode body =
          AirtableClient.JSON
              .createObjectNode()
              .put("pageSize", client.pollPageSize)
              .put(
                  "filterByFormula",
                  "IS_AFTER({"
                      + config.fieldId
                      + "}, DATETIME_PARSE(\""
                      + FORMULA_TIME.format(since)
                      + "\"))");
      body.putArray("sort")
          .addObject()
          .put("field", config.fieldId)
          .put("direction", seed ? "desc" : "asc");
      if (!position.offset.isEmpty()) body.put("offset", position.offset);
      RecordExchange response =
          exchange(
              context,
              "POST",
              "/v0/" + config.baseId + "/" + config.tableId + "/listRecords",
              AirtableClient.JSON.writeValueAsBytes(body));
      if (response.status == 422
          && response.kind == FailureKind.NOT_FOUND
          && !position.offset.isEmpty()
          && !restarted) {
        position.offset = "";
        position.scanSince = null;
        since = position.filterSince();
        restarted = true;
        continue;
      }
      JsonNode page = responseJson(response),
          rows = page.get("records"),
          offset = page.get("offset");
      if (rows == null
          || !rows.isArray()
          || rows.size() > client.pollPageSize
          || offset != null && !offset.isNull() && !offset.isTextual())
        throw new IOException("Invalid Airtable poll page");
      String next = offset == null || offset.isNull() ? "" : offset.textValue();
      if (next.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 1024)
        throw new IOException("Invalid Airtable poll offset");
      List<RecordChangedEvent> changes = new ArrayList<>();
      Instant oldest = null;
      for (JsonNode row : rows) {
        Record record;
        try {
          record = GetRecordQuery.decodeRecord(row);
        } catch (IllegalArgumentException invalid) {
          throw new IOException("Invalid Airtable changed record");
        }
        JsonNode cell = record.fields.get(fieldName);
        if (cell == null) {
          fieldName = "";
          throw new IOException("Airtable watched field must be resolved again");
        }
        if (!cell.isTextual()) throw new IOException("Airtable watched field requires a timestamp");
        Instant at;
        try {
          at = Rfc3339NanoTimestamp.fromWire(cell.textValue()).toOffsetDateTime().toInstant();
        } catch (RuntimeException invalid) {
          throw new IOException("Invalid Airtable modification time");
        }
        oldest = oldest == null || at.isBefore(oldest) ? at : oldest;
        changes.add(
            new RecordChangedEvent(
                config.baseId,
                config.tableId,
                Rfc3339NanoTimestamp.fromInstant(at),
                Duration.between(at, record.createdTime.toOffsetDateTime().toInstant())
                        .abs()
                        .compareTo(Duration.ofSeconds(1))
                    <= 0,
                record));
      }
      if (seed && oldest != null && !next.isEmpty()) position.seedFloor(oldest);
      List<TriggerEvent<RecordChangedEvent>> events = new ArrayList<>();
      for (RecordChangedEvent change : changes) {
        Instant at = change.lastModifiedTime.toOffsetDateTime().toInstant();
        if (!seed && position.delivered(change.record.id, at)) continue;
        if (!seed)
          events.add(
              new TriggerEvent<>(
                  change.record.id + "-" + EVENT_TIME.format(at),
                  at.atOffset(ZoneOffset.UTC),
                  change));
        position.deliver(change.record.id, at);
      }
      if (seed) return new Page(position.token(), events, false);
      position.offset = next;
      position.scanSince = next.isEmpty() ? null : since;
      if (next.isEmpty()) position.closeBurst();
      if (!events.isEmpty() || next.isEmpty())
        return new Page(position.token(), events, !next.isEmpty());
    }
    return new Page(position.token(), Collections.emptyList(), true);
  }

  private void resolveFieldName(TriggerContext context) throws IOException, InterruptedException {
    JsonNode schema =
        responseJson(exchange(context, "GET", "/v0/meta/bases/" + config.baseId + "/tables", null));
    for (JsonNode table : schema.path("tables"))
      if (config.tableId.equals(table.path("id").textValue())) {
        for (JsonNode field : table.path("fields"))
          if (config.fieldId.equals(field.path("id").textValue())) {
            JsonNode name = field.get("name"), result = field.path("options").get("result");
            if (!"lastModifiedTime".equals(field.path("type").textValue())
                || name == null
                || !name.isTextual()
                || name.textValue().isEmpty()
                || result != null
                    && !result.isNull()
                    && !"dateTime".equals(result.path("type").textValue()))
              throw new IOException("Invalid Airtable Last modified time field");
            fieldName = name.textValue();
            return;
          }
      }
    throw new IOException("Airtable watched field is missing");
  }

  private RecordExchange exchange(TriggerContext context, String method, String path, byte[] body)
      throws InterruptedException {
    client.pollQuota.await(context);
    return RecordExchange.sendTable(
        client, call, method, config.baseId, path, Receipt.empty(), body);
  }

  private static JsonNode responseJson(RecordExchange exchange) throws IOException {
    if (exchange.kind == FailureKind.RATE_LIMIT) throw new RateLimited(exchange.delay);
    if (exchange.kind != null) throw new IOException("Airtable poll request failed");
    try {
      JsonNode node = AirtableClient.JSON.readTree(exchange.body);
      if (node == null || !node.isObject()) throw new IOException();
      return node;
    } catch (IOException malformed) {
      throw new IOException("Invalid Airtable poll response");
    }
  }

  static final class Page {
    final String token;
    final List<TriggerEvent<RecordChangedEvent>> events;
    final boolean hasMore;

    Page(String token, List<TriggerEvent<RecordChangedEvent>> events, boolean more) {
      this.token = token;
      this.events = events;
      this.hasMore = more;
    }
  }

  static final class RateLimited extends IOException {
    final Duration retryAfter;

    RateLimited(Duration delay) {
      super("Airtable poll is rate limited");
      retryAfter = delay;
    }
  }

  static final class InvalidCursor extends IOException {}
}
