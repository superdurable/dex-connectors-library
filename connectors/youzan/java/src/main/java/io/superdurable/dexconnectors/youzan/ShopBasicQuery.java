// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ShopBasicQuery implements Query<GetShopBasicInput, ShopBasic> {
  private final YouzanClient client;
  private final QueryDefinition definition;

  ShopBasicQuery(YouzanClient client) {
    this.client = client;
    definition = YouzanClient.definition("getShopBasic", QueryDefinition.class);
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ShopBasic> invoke(Call call, GetShopBasicInput input)
      throws InterruptedException {
    try {
      try (ProviderHttpResponse response = client.lookup(call)) {
        int status = response.getStatusCode();
        Duration delay =
            ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
        if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
        byte[] body;
        try {
          body = response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
          return failed(
              "invalidResponse",
              FailureKind.RESPONSE_TOO_LARGE,
              "Response exceeded configured limit");
        }
        if (status != 200) return rejected();
        try {
          JsonNode wire =
              YouzanClient.JSON.readTree(
                  StandardCharsets.UTF_8
                      .newDecoder()
                      .decode(java.nio.ByteBuffer.wrap(body))
                      .toString());
          JsonNode success = field(wire, "success");
          if (!success.isMissingNode() && !success.isNull() && !success.isBoolean())
            return invalidResponse();
          long code = integer(wire, "code");
          text(wire, "message");
          JsonNode data = field(wire, "data");
          ShopBasic shop =
              data.isNull() || data.isMissingNode()
                  ? ShopBasic.empty()
                  : new ShopBasic(
                      integer(data, "sid"),
                      text(data, "name"),
                      text(data, "logo"),
                      text(data, "url"),
                      integer(data, "role"),
                      integer(data, "line_of_business"));
          if (!success.asBoolean()) {
            if (code == 161400100) return retry(FailureKind.AVAILABILITY, delay);
            return success.isBoolean() ? rejected() : invalidResponse();
          }
          if (code != 200 || shop.shopID <= 0 || shop.name.isEmpty()) return invalidResponse();
          return QueryAttempt.branch("found", shop, Receipt.empty(), null);
        } catch (IOException | IllegalArgumentException malformed) {
          return invalidResponse();
        }
      }
    } catch (YouzanClient.CredentialFailure invalid) {
      return failed("defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
    } catch (IOException unavailable) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO);
    }
  }

  private QueryAttempt<ShopBasic> failed(String branch, FailureKind kind, String message) {
    return QueryAttempt.branch(
        branch,
        ShopBasic.empty(),
        Receipt.empty(),
        new Failure(kind, "youzan", "getShopBasic", message));
  }

  private QueryAttempt<ShopBasic> retry(FailureKind kind, Duration delay) {
    return QueryAttempt.retry(
        new Failure(kind, "youzan", "getShopBasic", "Youzan request failed"), delay);
  }

  private static long integer(JsonNode wire, String key) {
    JsonNode field = field(wire, key);
    if (field.isNull() || field.isMissingNode()) return 0;
    if (!field.isIntegralNumber() || !field.canConvertToLong())
      throw new IllegalArgumentException();
    return field.longValue();
  }

  private QueryAttempt<ShopBasic> invalidResponse() {
    return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid Youzan shop metadata");
  }

  private QueryAttempt<ShopBasic> rejected() {
    return failed(
        "providerRejected", FailureKind.PROVIDER_REJECTION, "Youzan rejected the shop lookup");
  }

  private static JsonNode field(JsonNode wire, String key) {
    JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
    if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
    Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> entry = fields.next();
      if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
    }
    return result;
  }

  private static String text(JsonNode wire, String key) {
    JsonNode value = field(wire, key);
    if (value.isMissingNode() || value.isNull()) return "";
    if (!value.isTextual()) throw new IllegalArgumentException();
    return value.textValue();
  }
}
