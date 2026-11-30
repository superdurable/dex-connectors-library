// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sfexpress.SFExpressResponse.FailureResponse;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.util.*;

final class QueryRoutesQuery implements Query<QueryRoutesInput, RouteQueryResult> {
  private final SFExpressClient client;
  private final QueryDefinition definition =
      SFExpressClient.definition("queryRoutes", QueryDefinition.class);

  QueryRoutesQuery(SFExpressClient client) {
    this.client = client;
    definition.validate();
  }

  public QueryDefinition definition() {
    return definition;
  }

  public QueryAttempt<RouteQueryResult> invoke(Call call, QueryRoutesInput input)
      throws InterruptedException {
    try {
      if (input == null
          || input.waybillNumber == null
          || !input.waybillNumber.matches("[A-Z0-9]{8,30}"))
        throw failure("defect", FailureKind.VALIDATION);
      SFExpressCredentials credentials;
      try {
        credentials = client.credentials.resolve(call);
        if (credentials == null
            || credentials.partnerId == null
            || !credentials.partnerId.matches("[!-~]{1,64}")
            || !validCheckword(credentials.checkword.reveal()))
          throw failure("defect", FailureKind.AUTHENTICATION);
      } catch (IOException | RuntimeException unavailable) {
        throw failure("defect", FailureKind.AUTHENTICATION);
      }
      String timestamp = Long.toString(client.clock.instant().getEpochSecond());
      String message =
          "{\"language\":\"0\",\"trackingType\":\"1\",\"trackingNumber\":[\""
              + input.waybillNumber
              + "\"],\"methodType\":\"1\"}";
      Map<String, List<String>> form = new TreeMap<>();
      form.put("timestamp", Collections.singletonList(timestamp));
      form.put("partnerID", Collections.singletonList(credentials.partnerId));
      form.put("msgData", Collections.singletonList(message));
      form.put("requestID", Collections.singletonList(requestId()));
      form.put("serviceCode", Collections.singletonList("EXP_RECE_SEARCH_ROUTES"));
      form.put(
          "msgDigest",
          Collections.singletonList(digest(message + timestamp + credentials.checkword.reveal())));
      ProviderHttpRequest request =
          ProviderHttpRequest.newBuilder("POST", client.origin + "/std/service")
              .header("Accept", "application/json")
              .header("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
              .body(ProviderHttp.encodeQueryValues(form).getBytes(StandardCharsets.UTF_8))
              .build();
      return QueryAttempt.branch(
          "found", SFExpressResponse.fetch(client, request, input.waybillNumber), Receipt.empty());
    } catch (FailureResponse issue) {
      Failure failure =
          new Failure(issue.kind, "sfexpress", "queryRoutes", "SF Express route query failed");
      return issue.branch.isEmpty()
          ? QueryAttempt.retry(failure, issue.delay)
          : QueryAttempt.branch(
              issue.branch,
              new RouteQueryResult("", Collections.emptyList()),
              Receipt.empty(),
              failure);
    }
  }

  private static boolean validCheckword(String key) {
    if (key == null
        || key.isEmpty()
        || key.getBytes(StandardCharsets.UTF_8).length > 2048
        || !StandardCharsets.UTF_8.newEncoder().canEncode(key)) return false;
    return !space(key.codePointAt(0)) && !space(key.codePointBefore(key.length()));
  }

  private static boolean space(int c) {
    return c == 0x85 || Character.isSpaceChar(c) || (c >= 9 && c <= 13);
  }

  private String requestId() throws FailureResponse {
    try {
      byte[] bytes = client.nonce.get();
      if (bytes == null || bytes.length != 16) throw new IllegalStateException();
      ByteBuffer buffer = ByteBuffer.wrap(bytes);
      return new UUID(
              (buffer.getLong() & ~0xf000L) | 0x4000L,
              (buffer.getLong() & 0x3fffffffffffffffL) | Long.MIN_VALUE)
          .toString();
    } catch (RuntimeException unavailable) {
      throw failure("", FailureKind.AVAILABILITY);
    }
  }

  private static String digest(String payload) {
    String encoded =
        ProviderHttp.encodeQueryValues(
                Collections.singletonMap("v", Collections.singletonList(payload)))
            .substring(2);
    try {
      return Base64.getEncoder()
          .encodeToString(
              MessageDigest.getInstance("MD5").digest(encoded.getBytes(StandardCharsets.US_ASCII)));
    } catch (NoSuchAlgorithmException missing) {
      throw new IllegalStateException("MD5 required for SF Express signatures", missing);
    }
  }

  static RouteQueryResult decode(JsonNode envelope, String waybill, Duration delay)
      throws IOException, FailureResponse {
    String code = SFExpressResponse.string(envelope, "apiResultCode");
    if (code.isEmpty()) throw SFExpressResponse.protocol();
    if (!code.equals("A1000")) throw rejection(code, delay);
    JsonNode business =
        SFExpressClient.JSON.readTree(SFExpressResponse.string(envelope, "apiResultData"));
    if (business == null || !business.isObject()) throw SFExpressResponse.protocol();
    JsonNode success = SFExpressResponse.field(business, "success");
    if (success == null || !success.isBoolean()) throw SFExpressResponse.protocol();
    String error = SFExpressResponse.string(business, "errorCode");
    if (!success.booleanValue()) throw rejection(error, delay);
    JsonNode data = SFExpressResponse.field(business, "msgData");
    JsonNode responses = data == null ? null : SFExpressResponse.field(data, "routeResps");
    if (responses == null || !responses.isArray() || responses.size() != 1)
      throw SFExpressResponse.protocol();
    JsonNode entry = responses.get(0);
    if (!waybill.equals(SFExpressResponse.string(entry, "mailNo")))
      throw SFExpressResponse.protocol();
    JsonNode routes = SFExpressResponse.field(entry, "routes");
    if (routes == null || !routes.isArray() || routes.size() > 100)
      throw SFExpressResponse.protocol();
    List<RouteEvent> result = new ArrayList<>();
    for (JsonNode route : routes) {
      String time = SFExpressResponse.string(route, "acceptTime"),
          opcode = SFExpressResponse.string(route, "opcode");
      if (time.isEmpty() || opcode.isEmpty() || SFExpressResponse.string(route, "remark").isEmpty())
        throw SFExpressResponse.protocol();
      result.add(new RouteEvent(time, opcode));
    }
    return new RouteQueryResult(waybill, result);
  }

  private static FailureResponse rejection(String code, Duration delay) {
    if (code.equals("A1005") || code.equals("A1009") || code.equals("A1099"))
      return new FailureResponse("", FailureKind.AVAILABILITY, delay);
    return failure("providerRejected", FailureKind.PROVIDER_REJECTION);
  }

  private static FailureResponse failure(String branch, FailureKind kind) {
    return new FailureResponse(branch, kind, Duration.ZERO);
  }
}
