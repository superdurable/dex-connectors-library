// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class ListRecordsQuery implements Query<ListRecordsInput, RecordPage> {
  private final AirtableClient client;
  private final QueryDefinition definition =
      AirtableClient.definition("listRecords", QueryDefinition.class);

  ListRecordsQuery(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<RecordPage> invoke(Call call, ListRecordsInput input)
      throws InterruptedException {
    ObjectNode request;
    try {
      request = requestBody(input);
    } catch (IllegalArgumentException invalid) {
      return branch(
          "defect", FailureKind.VALIDATION, "Invalid Airtable list parameters", Receipt.empty());
    }
    Receipt receipt =
        Receipt.newBuilder().providerObjectId(input.baseId + "/" + input.tableIdOrName).build();
    RecordExchange exchange =
        RecordExchange.sendTable(
            client,
            call,
            "POST",
            input.baseId,
            "/v0/"
                + input.baseId
                + "/"
                + RecordExchange.escapeSegment(input.tableIdOrName)
                + "/listRecords",
            receipt,
            request.toString().getBytes(StandardCharsets.UTF_8));
    if (exchange.kind != null) {
      if (exchange.branch.isEmpty())
        return QueryAttempt.retry(
            new Failure(exchange.kind, "airtable", "listRecords", exchange.message),
            exchange.delay);
      String selected = exchange.branch;
      if (selected.equals("notFound")) selected = "providerRejected";
      else if (selected.equals("providerRejected") && exchange.kind == FailureKind.NOT_FOUND)
        selected = "offsetExpired";
      return branch(selected, exchange.kind, exchange.message, exchange.receipt);
    }
    try {
      Map<String, JsonNode> page =
          GetRecordQuery.providerFields(AirtableClient.JSON.readTree(exchange.body));
      JsonNode rows = page.get("records"), cursor = page.get("offset");
      require(rows != null && rows.isArray() && rows.size() <= request.path("pageSize").asInt());
      String offset = "";
      if (cursor != null && !cursor.isNull()) {
        require(cursor.isTextual() && bytes(cursor.textValue()) <= 1024);
        offset = cursor.textValue();
      }
      List<Record> records = new ArrayList<>();
      for (JsonNode row : rows) records.add(GetRecordQuery.decodeRecord(row));
      return QueryAttempt.branch(
          "listed",
          new RecordPage(records, offset, request.path("filterByFormula").asText("")),
          receipt,
          null);
    } catch (IOException | IllegalArgumentException invalid) {
      return branch("invalidResponse", FailureKind.PROTOCOL, "Invalid Airtable page", receipt);
    }
  }

  private static QueryAttempt<RecordPage> branch(
      String name, FailureKind kind, String message, Receipt receipt) {
    return QueryAttempt.branch(
        name,
        new RecordPage(Collections.emptyList(), "", ""),
        receipt,
        new Failure(kind, "airtable", "listRecords", message));
  }

  private static ObjectNode requestBody(ListRecordsInput input) {
    require(
        input != null
            && input.baseId.matches("app[A-Za-z0-9]{14}")
            && RecordExchange.validIdentifier(input.tableIdOrName)
            && input.pageSize >= 0
            && input.pageSize <= 100
            && bytes(input.offset) <= 1024
            && input.fields.size() <= 500
            && input.filters.size() <= 25
            && bytes(input.formula) <= 16000
            && input.sort.size() <= 10);
    ObjectNode body = AirtableClient.JSON.createObjectNode();
    body.put("pageSize", input.pageSize == 0 ? 100 : input.pageSize);
    List<String> terms = new ArrayList<>();
    for (FieldEqualityFilter filter : input.filters) terms.add(condition(filter));
    if (!input
        .formula
        .codePoints()
        .allMatch(c -> Character.isWhitespace(c) || Character.isSpaceChar(c) || c == 0x85))
      terms.add("(" + input.formula + ")");
    String formula =
        terms.size() > 1 ? "AND(" + String.join(", ", terms) + ")" : String.join("", terms);
    require(bytes(formula) <= 16000);
    if (!formula.isEmpty()) body.put("filterByFormula", formula);
    if (!input.offset.isEmpty()) body.put("offset", input.offset);
    if (!input.viewIdOrName.isEmpty()) {
      require(RecordExchange.validIdentifier(input.viewIdOrName));
      body.put("view", input.viewIdOrName);
    }
    if (!input.fields.isEmpty()) {
      for (String field : input.fields) require(RecordExchange.validIdentifier(field));
      body.set("fields", AirtableClient.JSON.valueToTree(new LinkedHashSet<>(input.fields)));
    }
    if (!input.sort.isEmpty()) {
      for (RecordSort sort : input.sort)
        require(
            sort != null
                && RecordExchange.validIdentifier(sort.field)
                && Arrays.asList("", "asc", "desc").contains(sort.direction));
      body.set("sort", AirtableClient.JSON.valueToTree(input.sort));
    }
    return body;
  }

  private static String condition(FieldEqualityFilter filter) {
    require(
        filter != null
            && RecordExchange.validIdentifier(filter.field)
            && filter.field.indexOf('{') < 0
            && filter.field.indexOf('}') < 0
            && filter.field.indexOf('\\') < 0);
    require(
        (filter.text == null ? 0 : 1)
                + (filter.number == null ? 0 : 1)
                + (filter.checkbox == null ? 0 : 1)
            == 1);
    String reference = "{" + filter.field + "}";
    if (filter.text != null) {
      require(
          filter.text.indexOf('\\') < 0
              && filter.text.codePoints().noneMatch(Character::isISOControl));
      return reference + " = \"" + filter.text.replace("\"", "\\\"") + "\"";
    }
    if (filter.number != null) {
      require(Double.isFinite(filter.number));
      String literal =
          Double.doubleToRawLongBits(filter.number) == Long.MIN_VALUE
              ? "-0"
              : BigDecimal.valueOf(filter.number).stripTrailingZeros().toPlainString();
      return reference + " = " + literal;
    }
    return filter.checkbox ? reference + " = TRUE()" : "NOT(" + reference + ")";
  }

  private static int bytes(String value) {
    return value.getBytes(StandardCharsets.UTF_8).length;
  }

  private static void require(boolean valid) {
    if (!valid) throw new IllegalArgumentException("Invalid Airtable page");
  }
}
