// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Function;

final class ContractPages {
  private ContractPages() {}

  static String contractPath(String id, String suffix) {
    return validId(id) ? "/contracts/" + id + suffix : null;
  }

  static String pagePath(String path, String key, String cursor, long limit) {
    if (path == null || !validCursor(cursor) || limit < 0 || limit > 100) return null;
    Map<String, List<String>> parameters = new TreeMap<>();
    if (!cursor.isEmpty()) parameters.put(key, Collections.singletonList(cursor));
    if (limit > 0) parameters.put("limit", Collections.singletonList(Long.toString(limit)));
    return parameters.isEmpty() ? path : path + "?" + ProviderHttp.encodeQueryValues(parameters);
  }

  static ContractStatus contract(JsonNode wire, String expected) {
    ContractStatus value = summary(field(wire, "data"));
    if (!value.id.equals(expected)) throw new IllegalArgumentException();
    return value;
  }

  static ContractPage contractPage(JsonNode wire) {
    JsonNode page = field(wire, "page");
    String cursor = absent(page) ? "" : text(page, "cursor");
    if (!validCursor(cursor)) throw new IllegalArgumentException();
    return new ContractPage(rows(wire, 100, ContractPages::summary), cursor);
  }

  static ContractTaskList tasks(JsonNode wire) {
    return new ContractTaskList(
        rows(wire, 1000, row -> new ContractTask(required(row, "id"), required(row, "status"))));
  }

  static ContractAmendmentPage amendments(JsonNode wire) {
    return new ContractAmendmentPage(
        rows(
            wire,
            100,
            row ->
                new ContractAmendment(
                    required(row, "id"), required(row, "status"), text(row, "sign_status"))),
        continuation(wire, "cursor"));
  }

  static TerminationReasonPage reasons(JsonNode wire) {
    return new TerminationReasonPage(
        rows(
            wire,
            100,
            row ->
                new TerminationReason(
                    required(row, "id"), required(row, "name"), text(row, "frequency"))),
        continuation(wire, "next_cursor"));
  }

  private static ContractStatus summary(JsonNode row) {
    String id = required(row, "id");
    if (!validId(id)) throw new IllegalArgumentException();
    return new ContractStatus(id, required(row, "type"), required(row, "status"));
  }

  private static String continuation(JsonNode wire, String key) {
    String cursor = text(wire, key);
    JsonNode more = field(wire, "has_more");
    if (!validCursor(cursor)
        || (!absent(more) && !more.isBoolean())
        || (more.asBoolean() && cursor.isEmpty())) throw new IllegalArgumentException();
    return more.asBoolean() ? cursor : "";
  }

  private static <T> List<T> rows(JsonNode wire, int maximum, Function<JsonNode, T> project) {
    JsonNode data = field(wire, "data");
    if (!data.isArray() || data.size() > maximum) throw new IllegalArgumentException();
    List<T> result = new ArrayList<>(data.size());
    data.forEach(row -> result.add(project.apply(row)));
    return result;
  }

  private static JsonNode field(JsonNode row, String name) {
    if (row == null || !row.isObject()) throw new IllegalArgumentException();
    JsonNode result = MissingNode.getInstance();
    Iterator<Map.Entry<String, JsonNode>> fields = row.fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> entry = fields.next();
      if (entry.getKey().equalsIgnoreCase(name)) result = entry.getValue();
    }
    return result;
  }

  private static boolean absent(JsonNode value) {
    return value.isNull() || value.isMissingNode();
  }

  private static String text(JsonNode row, String key) {
    JsonNode value = field(row, key);
    if (absent(value)) return "";
    if (!value.isTextual()) throw new IllegalArgumentException();
    return value.textValue();
  }

  private static String required(JsonNode row, String key) {
    String value = text(row, key);
    if (value
        .codePoints()
        .allMatch(c -> Character.isSpaceChar(c) || (c >= 9 && c <= 13) || c == 0x85))
      throw new IllegalArgumentException();
    return value;
  }

  private static boolean validCursor(String value) {
    return value != null
        && value.length() <= 4096
        && value.indexOf(0) < 0
        && value.indexOf('\r') < 0
        && value.indexOf('\n') < 0
        && StandardCharsets.UTF_8.newEncoder().canEncode(value)
        && value.getBytes(StandardCharsets.UTF_8).length <= 4096;
  }

  private static boolean validId(String value) {
    return value != null && value.matches("[0-9A-Za-z_-]{1,128}");
  }
}
