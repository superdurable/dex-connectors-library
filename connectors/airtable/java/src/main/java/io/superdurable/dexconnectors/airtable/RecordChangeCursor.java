// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.*;

final class RecordChangeCursor {
  private static final int MAX_SEEN = 2000;
  private final String fieldId;
  private Instant after, floor, burst;
  private final List<Seen> seen = new ArrayList<>();
  Instant scanSince;
  String offset = "";

  RecordChangeCursor(String fieldId) {
    this.fieldId = fieldId;
  }

  static RecordChangeCursor decode(String token, String fieldId)
      throws RecordChangeFetcher.InvalidCursor {
    try {
      JsonNode json = AirtableClient.JSON.readTree(token);
      if (!json.path("v").isIntegralNumber()
          || !json.path("v").canConvertToInt()
          || json.path("v").intValue() != 2
          || !fieldId.equals(text(json, "fieldId"))) throw new IllegalArgumentException();
      RecordChangeCursor pos = new RecordChangeCursor(fieldId);
      pos.after = parse(text(json, "after"));
      pos.floor = parse(text(json, "floor"));
      pos.burst = parse(text(json, "burst"));
      JsonNode values = json.get("seen");
      if (values != null && !values.isNull()) {
        if (!values.isArray() || values.size() > MAX_SEEN) throw new IllegalArgumentException();
        for (JsonNode item : values) {
          String entry = item.textValue();
          if (pos.after == null || entry == null || !entry.matches("rec[A-Za-z0-9]{14}:[+]?[0-9]+"))
            throw new IllegalArgumentException();
          pos.seen.add(
              new Seen(
                  entry.substring(0, 17),
                  millis(pos.after).minusMillis(Long.parseLong(entry.substring(18)))));
        }
      }
      if (pos.after == null && (pos.floor != null || pos.burst != null))
        throw new IllegalArgumentException();
      JsonNode scan = json.get("scan");
      if (scan != null && !scan.isNull()) {
        pos.scanSince = parse(text(scan, "since"));
        pos.offset = text(scan, "offset");
        if (pos.scanSince == null || pos.offset.isEmpty()) throw new IllegalArgumentException();
      }
      return pos;
    } catch (RuntimeException | IOException invalid) {
      throw new RecordChangeFetcher.InvalidCursor();
    }
  }

  String token() {
    ObjectNode doc =
        GoCompatibleJson.newObject().put("v", 2).put("fieldId", fieldId).put("after", wire(after));
    if (floor != null) doc.put("floor", wire(floor));
    if (burst != null) doc.put("burst", wire(burst));
    if (!seen.isEmpty()) {
      com.fasterxml.jackson.databind.node.ArrayNode array = doc.putArray("seen");
      for (Seen value : seen)
        array.add(value.id + ":" + ChronoUnit.MILLIS.between(value.at, millis(after)));
    }
    if (!offset.isEmpty())
      doc.putObject("scan").put("since", wire(scanSince)).put("offset", offset);
    return new String(GoCompatibleJson.encode(doc), StandardCharsets.UTF_8);
  }

  void seedFloor(Instant oldest) {
    floor = millis(oldest).plusMillis(1);
  }

  Instant filterSince() {
    return after == null ? Instant.EPOCH : millis(lowerBound().minusSeconds(1));
  }

  boolean delivered(String id, Instant at) {
    if (after != null && at.isBefore(lowerBound())) return true;
    Instant truncated = millis(at);
    for (Seen s : seen) if (s.id.equals(id) && s.at.equals(truncated)) return true;
    return false;
  }

  void deliver(String id, Instant at) {
    if (burst != null && at.isAfter(burst)) closeBurst();
    after = later(after, at);
    seen.add(new Seen(id, millis(at)));
    bound();
  }

  void closeBurst() {
    if (burst != null) {
      floor = later(floor, burst.plusMillis(1));
      burst = null;
    }
    bound();
  }

  private void bound() {
    if (after == null) return;
    Instant lower = lowerBound();
    seen.removeIf(s -> s.at.isBefore(lower));
    if (seen.size() <= MAX_SEEN) return;
    seen.sort(Comparator.comparing(s -> s.at));
    Instant dropped = seen.get(seen.size() - MAX_SEEN - 1).at;
    seen.removeIf(s -> !s.at.isAfter(dropped));
    if (dropped.isBefore(millis(after))) floor = later(floor, dropped.plusMillis(1));
    else burst = later(burst, dropped);
  }

  private Instant lowerBound() {
    return later(floor, after.minusSeconds(5));
  }

  private static Instant later(Instant first, Instant second) {
    return first == null || second.isAfter(first) ? second : first;
  }

  private static Instant millis(Instant at) {
    return at.truncatedTo(ChronoUnit.MILLIS);
  }

  private static Instant parse(String value) {
    return value.isEmpty()
        ? null
        : Rfc3339NanoTimestamp.fromWire(value).toOffsetDateTime().toInstant();
  }

  private static String wire(Instant at) {
    return at == null ? "" : Rfc3339NanoTimestamp.fromInstant(at).toWire();
  }

  private static String text(JsonNode obj, String key) {
    JsonNode value = obj.get(key);
    if (value == null || value.isNull()) return "";
    if (!value.isTextual()) throw new IllegalArgumentException();
    return value.textValue();
  }

  private static final class Seen {
    final String id;
    final Instant at;

    Seen(String id, Instant at) {
      this.id = id;
      this.at = at;
    }
  }
}
