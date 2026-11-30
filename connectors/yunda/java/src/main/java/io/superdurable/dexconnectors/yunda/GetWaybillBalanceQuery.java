// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;

final class GetWaybillBalanceQuery
    implements Query<GetWaybillBalanceInput, GetWaybillBalanceOutput> {
  private final YundaClient client;
  private final QueryDefinition definition =
      YundaClient.definition("getWaybillBalance", QueryDefinition.class);

  GetWaybillBalanceQuery(YundaClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<GetWaybillBalanceOutput> invoke(Call call, GetWaybillBalanceInput input)
      throws InterruptedException {
    YundaCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (credentials == null
          || !valid(credentials.appKey)
          || !valid(credentials.appSecret)
          || !valid(credentials.partnerID)
          || !valid(credentials.baimaSecret)) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    try {
      String json =
          YundaClient.JSON
              .createObjectNode()
              .put("appid", credentials.appKey.reveal())
              .put("partner_id", credentials.partnerID.reveal())
              .put("secret", credentials.baimaSecret.reveal())
              .put("type", "common")
              .toString();
      byte[] body =
          json.replace("&", "\\u0026")
              .replace("<", "\\u003c")
              .replace(">", "\\u003e")
              .replace("\u2028", "\\u2028")
              .replace("\u2029", "\\u2029")
              .getBytes(StandardCharsets.UTF_8);
      ProviderHttpRequest request =
          ProviderHttpRequest.newBuilder(
                  "POST", "https://openapi.yundaex.com/openapi-api/v1/accountOrder/searchCount")
              .header("Content-Type", "application/json")
              .header("Accept", "application/json")
              .header("App-Key", credentials.appKey.reveal())
              .header("Sign", signature(body, credentials.appSecret.reveal()))
              .header("Req-Time", Long.toString(client.clock.millis()))
              .body(body)
              .build();
      YundaResponse response = YundaResponse.fetch(client, request);
      JsonNode wire = response.body,
          code = YundaResponse.field(wire, "code"),
          result = YundaResponse.field(wire, "result"),
          data = YundaResponse.field(wire, "data");
      if (code == null
          || !code.isTextual()
          || result == null
          || !result.isBoolean()
          || (data != null && !data.isNull() && !data.isObject())) throw YundaResponse.protocol();
      if (data == null) data = YundaClient.JSON.createObjectNode();
      String status = YundaResponse.string(data, "status"),
          free = YundaResponse.string(data, "free_num"),
          paid = YundaResponse.string(data, "remain_num");
      if (code.textValue().equals("7777"))
        return QueryAttempt.retry(failure(FailureKind.AVAILABILITY), response.delay);
      if (!code.textValue().equals("0000") || !result.booleanValue())
        return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
      if (!"1".equals(status)) throw YundaResponse.protocol();
      return QueryAttempt.branch(
          "found", new GetWaybillBalanceOutput(count(free), count(paid)), Receipt.empty(), null);
    } catch (YundaResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private static String signature(byte[] body, String secret) {
    try {
      java.security.MessageDigest digest = java.security.MessageDigest.getInstance("MD5");
      digest.update(body);
      digest.update((byte) '_');
      byte[] bytes = digest.digest(secret.getBytes(StandardCharsets.UTF_8));
      StringBuilder hex = new StringBuilder(32);
      for (byte value : bytes)
        hex.append(Character.forDigit((value & 255) >>> 4, 16))
            .append(Character.forDigit(value & 15, 16));
      return hex.toString();
    } catch (java.security.NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException("MD5 unavailable", unavailable);
    }
  }

  private static boolean valid(SecretString key) {
    if (key == null) return false;
    String value = key.reveal();
    return !value.isEmpty()
        && value.getBytes(StandardCharsets.UTF_8).length <= 1024
        && !space(value.codePointAt(0))
        && !space(value.codePointBefore(value.length()))
        && value.codePoints().noneMatch(c -> c < 32 || c == 127);
  }

  private static boolean space(int c) {
    return Character.isSpaceChar(c) || c == 0x85 || c >= 9 && c <= 13;
  }

  private static long count(String value) throws YundaResponse.FailureResponse {
    if (value.length() > 19 || !value.matches("[+-]?[0-9]+")) throw YundaResponse.protocol();
    try {
      long count = Long.parseLong(value);
      if (count < 0) throw YundaResponse.protocol();
      return count;
    } catch (NumberFormatException invalid) {
      throw YundaResponse.protocol();
    }
  }

  private static QueryAttempt<GetWaybillBalanceOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name, new GetWaybillBalanceOutput(0, 0), Receipt.empty(), failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "yunda", "getWaybillBalance", "Yunda balance query could not be completed");
  }
}
