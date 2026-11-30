// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.TimeUnit;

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
    if (input == null
        || !input.baseId.matches("app[A-Za-z0-9]{14}")
        || !input.recordId.matches("rec[A-Za-z0-9]{14}")
        || input.tableIdOrName.isEmpty()
        || !StandardCharsets.UTF_8.newEncoder().canEncode(input.tableIdOrName)
        || input.tableIdOrName.getBytes(StandardCharsets.UTF_8).length > 1000
        || input.tableIdOrName.codePoints().anyMatch(Character::isISOControl))
      return branch(
          "defect",
          FailureKind.VALIDATION,
          "Invalid Airtable base, table, or record identifier",
          Receipt.empty());
    long wait = client.reserveRequest(input.baseId);
    if (wait > Duration.ofSeconds(2).toNanos())
      return retry(FailureKind.RATE_LIMIT, Duration.ofNanos(wait));
    TimeUnit.NANOSECONDS.sleep(wait);
    long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
    String token;
    try {
      token = client.token(call);
    } catch (AirtableClient.CredentialFailure invalid) {
      return branch(
          "defect", FailureKind.AUTHENTICATION, "Invalid Airtable credentials", Receipt.empty());
    } catch (ReauthorizationRequiredException invalid) {
      return branch(
          "providerRejected",
          FailureKind.AUTHENTICATION,
          "Airtable requires reauthorization",
          Receipt.empty());
    } catch (AirtableClient.CredentialUnavailable unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
    String path =
        "/v0/" + input.baseId + "/" + escapeSegment(input.tableIdOrName) + "/" + input.recordId;
    Receipt receipt = Receipt.newBuilder().providerObjectId(input.recordId).build();
    try (ProviderHttpResponse response = client.send("GET", path, token, deadline)) {
      byte[] body = response.readBoundedBody(client.byteLimit());
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) {
        client.holdAfterRateLimit(input.baseId);
        return retry(
            FailureKind.RATE_LIMIT,
            delay.compareTo(Duration.ofSeconds(30)) < 0 ? Duration.ofSeconds(30) : delay);
      }
      if (status == 408 || status >= 500 && status != 501)
        return retry(FailureKind.AVAILABILITY, delay);
      if (status == 404)
        return branch(
            "notFound", FailureKind.NOT_FOUND, "Airtable did not find the record", receipt);
      if (status < 200 || status >= 300)
        return branch(
            "providerRejected",
            failureKind(status, body),
            "Airtable rejected the request",
            receipt);
      try {
        Record record = decodeRecord(body, input.recordId);
        return QueryAttempt.branch("found", record, receipt, null);
      } catch (IOException | IllegalArgumentException invalid) {
        return branch(
            "invalidResponse", FailureKind.PROTOCOL, "Invalid Airtable record response", receipt);
      }
    } catch (BodyTooLargeException oversized) {
      return branch(
          "invalidResponse",
          FailureKind.RESPONSE_TOO_LARGE,
          "Airtable response exceeds configured limit",
          receipt);
    } catch (AirtableClient.AttemptExpired expired) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    } catch (IOException error) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  static Record decodeRecord(byte[] body, String expected) throws IOException {
    JsonNode wire = AirtableClient.JSON.readTree(body);
    if (wire == null || !wire.isObject())
      throw new IllegalArgumentException("Invalid Airtable record");
    Map<String, JsonNode> values = new LinkedHashMap<>();
    wire.fields()
        .forEachRemaining(
            field -> values.put(field.getKey().toLowerCase(Locale.ROOT), field.getValue()));
    JsonNode id = values.get("id"),
        created = values.get("createdtime"),
        fields = values.get("fields");
    if (id == null
        || !expected.equals(id.textValue())
        || created == null
        || !created.isTextual()
        || fields != null && !fields.isNull() && !fields.isObject())
      throw new IllegalArgumentException("Invalid Airtable record");
    Rfc3339NanoTimestamp timestamp = Rfc3339NanoTimestamp.fromWire(created.textValue());
    Map<String, JsonNode> cells = new LinkedHashMap<>();
    if (fields != null)
      fields.fields().forEachRemaining(field -> cells.put(field.getKey(), field.getValue()));
    return new Record(
        expected,
        Rfc3339NanoTimestamp.fromInstant(timestamp.toOffsetDateTime().toInstant()),
        cells);
  }

  static String escapeSegment(String value) {
    final String hex = "0123456789ABCDEF";
    StringBuilder result = new StringBuilder();
    for (byte raw : value.getBytes(StandardCharsets.UTF_8)) {
      int b = raw & 255;
      if (b >= '0' && b <= '9'
          || b >= 'a' && b <= 'z'
          || b >= 'A' && b <= 'Z'
          || "-_.~$&+:=@".indexOf(b) >= 0) result.append((char) b);
      else result.append('%').append(hex.charAt(b >> 4)).append(hex.charAt(b & 15));
    }
    return result.toString();
  }

  private static FailureKind failureKind(int status, byte[] body) {
    if (status == 401) return FailureKind.AUTHENTICATION;
    if (status == 403) return FailureKind.AUTHORIZATION;
    if (status == 422 && body.length <= ProviderHttp.MAX_ERROR_BODY_BYTES) {
      try {
        JsonNode wire = AirtableClient.JSON.readTree(body);
        if (wire != null
            && ("LIST_RECORDS_ITERATOR_NOT_AVAILABLE".equals(wire.at("/error/type").textValue())
                || "LIST_RECORDS_ITERATOR_NOT_AVAILABLE".equals(wire.path("error").textValue())))
          return FailureKind.NOT_FOUND;
      } catch (IOException invalid) {
        return FailureKind.VALIDATION;
      }
    }
    if (status == 400 || status == 413 || status == 422) return FailureKind.VALIDATION;
    if (status >= 300 && status < 400) return FailureKind.PROTOCOL;
    return FailureKind.PROVIDER_REJECTION;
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
