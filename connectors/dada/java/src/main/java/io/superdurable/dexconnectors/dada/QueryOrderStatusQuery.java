// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.*;
import java.util.*;

final class QueryOrderStatusQuery implements Query<QueryOrderStatusInput, OrderStatus> {
  private final DadaClient client;
  private final Clock clock;
  private static final QueryDefinition DEFINITION =
      DadaClient.definition("queryOrderStatus", QueryDefinition.class);

  QueryOrderStatusQuery(DadaClient client) {
    this(client, Clock.systemUTC());
  }

  QueryOrderStatusQuery(DadaClient client, Clock clock) {
    this.client = client;
    this.clock = clock;
  }

  @Override
  public QueryDefinition definition() {
    return DEFINITION;
  }

  @Override
  public QueryAttempt<OrderStatus> invoke(Call call, QueryOrderStatusInput input)
      throws InterruptedException {
    String order = input == null ? "" : input.orderID;
    if (order.isEmpty()
        || !StandardCharsets.UTF_8.newEncoder().canEncode(order)
        || order.getBytes(StandardCharsets.UTF_8).length > 128
        || space(order.codePointAt(0))
        || space(order.codePointBefore(order.length()))
        || order.chars().anyMatch(c -> c < 32 || c == 127))
      return failed("defect", FailureKind.VALIDATION, "Dada order ID is invalid");
    Credentials credentials;
    try {
      credentials = client.resolveCredentials(call);
    } catch (IOException | RuntimeException unavailable) {
      return credentialFailure();
    }
    if (credentials == null
        || !validKey(credentials.appKey)
        || !validKey(credentials.appSecret.reveal())
        || !credentials.sourceID.matches("[0-9]{1,20}")) return credentialFailure();
    try (ProviderHttpResponse reply = client.queryOrder(envelope(order, credentials))) {
      int status = reply.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(reply.getHeaders().first("Retry-After"), clock.instant());
      if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
      byte[] body;
      try {
        body = reply.readBoundedBody(client.byteLimit());
      } catch (BodyTooLargeException tooLarge) {
        return failed(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Dada response exceeded the configured limit");
      }
      if (status != 200)
        return failed(
            "providerRejected", FailureKind.PROVIDER_REJECTION, "Dada rejected HTTP " + status);
      try {
        return decode(
            order,
            DadaClient.JSON.readTree(
                StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(body)).toString()));
      } catch (IOException invalid) {
        return malformed();
      }
    } catch (IOException transport) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  private byte[] envelope(String order, Credentials credentials) throws IOException {
    String body = goJson(Collections.singletonMap("order_id", order));
    String time = Long.toString(clock.instant().getEpochSecond());
    String secret = credentials.appSecret.reveal();
    String signed =
        secret
            + "app_key"
            + credentials.appKey
            + "body"
            + body
            + "formatjsonsource_id"
            + credentials.sourceID
            + "timestamp"
            + time
            + "v1.0"
            + secret;
    Map<String, String> fields = new TreeMap<>();
    fields.put("app_key", credentials.appKey);
    fields.put("body", body);
    fields.put("format", "json");
    try {
      fields.put(
          "signature",
          hex(MessageDigest.getInstance("MD5").digest(signed.getBytes(StandardCharsets.UTF_8)))
              .toUpperCase(Locale.ROOT));
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException(unavailable);
    }
    fields.put("source_id", credentials.sourceID);
    fields.put("timestamp", time);
    fields.put("v", "1.0");
    return goJson(fields).getBytes(StandardCharsets.UTF_8);
  }

  private static String goJson(Map<String, String> fields) throws IOException {
    return DadaClient.JSON
        .writeValueAsString(fields)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace(String.valueOf((char) 0x2028), "\\u2028")
        .replace(String.valueOf((char) 0x2029), "\\u2029");
  }

  private QueryAttempt<OrderStatus> decode(String order, JsonNode row) {
    if (row == null || !row.isObject()) return malformed();
    JsonNode status = field(row, "status"),
        code = field(row, "code"),
        result = field(row, "result");
    if (!status.isTextual() || !code.isIntegralNumber() || !code.canConvertToLong())
      return malformed();
    JsonNode orderID = field(result, "orderId"),
        state = field(result, "statusCode"),
        label = field(result, "statusMsg");
    if (!(result.isObject() || absent(result))
        || !(orderID.isTextual() || absent(orderID))
        || !(label.isTextual() || absent(label))
        || !((state.isIntegralNumber() && state.canConvertToLong()) || absent(state)))
      return malformed();
    if ("fail".equals(status.textValue()))
      return failed(
          "providerRejected",
          FailureKind.PROVIDER_REJECTION,
          "Dada rejected code " + code.longValue());
    if (!"success".equals(status.textValue())
        || code.longValue() != 0
        || !order.equals(orderID.textValue())
        || state.asLong() == 0
        || label.asText("").isEmpty()) return malformed();
    return QueryAttempt.branch(
        "found",
        new OrderStatus(order, state.longValue(), label.textValue()),
        Receipt.empty(),
        null);
  }

  private static boolean absent(JsonNode field) {
    return field.isNull() || field.isMissingNode();
  }

  private static JsonNode field(JsonNode row, String name) {
    JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
    Iterator<Map.Entry<String, JsonNode>> values = row.fields();
    while (values.hasNext()) {
      Map.Entry<String, JsonNode> value = values.next();
      if (name.equalsIgnoreCase(value.getKey())) result = value.getValue();
    }
    return result;
  }

  private static boolean space(int c) {
    return c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c);
  }

  private static boolean validKey(String key) {
    return !key.isEmpty()
        && key.length() <= 4096
        && key.chars().allMatch(c -> c >= 0x21 && c <= 0x7e);
  }

  private QueryAttempt<OrderStatus> malformed() {
    return failed("invalidResponse", FailureKind.PROTOCOL, "Dada returned an invalid order status");
  }

  private QueryAttempt<OrderStatus> credentialFailure() {
    return failed(
        "defect", FailureKind.AUTHENTICATION, "Dada credentials are unavailable or invalid");
  }

  private QueryAttempt<OrderStatus> failed(String branch, FailureKind kind, String message) {
    return QueryAttempt.branch(
        branch,
        new OrderStatus("", 0, ""),
        Receipt.empty(),
        new Failure(kind, "dada", "queryOrderStatus", message));
  }

  private QueryAttempt<OrderStatus> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(
        new Failure(kind, "dada", "queryOrderStatus", "Dada order request must be retried"), delay);
  }

  private static String hex(byte[] bytes) {
    StringBuilder text = new StringBuilder(bytes.length * 2);
    for (byte b : bytes) {
      text.append(Character.forDigit((b >>> 4) & 15, 16));
      text.append(Character.forDigit(b & 15, 16));
    }
    return text.toString();
  }
}
