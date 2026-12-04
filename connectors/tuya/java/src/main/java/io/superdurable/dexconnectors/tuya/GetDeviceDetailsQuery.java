// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.tuya.TuyaResponse.FailureResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.time.Duration;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class GetDeviceDetailsQuery implements Query<GetDeviceDetailsInput, DeviceDetail> {
  private static final String EMPTY_SHA256 =
      "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
  private final TuyaClient client;
  private final QueryDefinition definition =
      TuyaClient.definition("getDeviceDetails", QueryDefinition.class);

  GetDeviceDetailsQuery(TuyaClient client) {
    this.client = client;
    definition.validate();
  }

  public QueryDefinition definition() {
    return definition;
  }

  public QueryAttempt<DeviceDetail> invoke(Call call, GetDeviceDetailsInput input)
      throws InterruptedException {
    try {
      if (input == null
          || input.deviceId == null
          || !input.deviceId.matches("[A-Za-z0-9_-]{1,128}"))
        throw branch("defect", FailureKind.VALIDATION);
      TuyaCredentials keys;
      try {
        keys = client.credentials.resolve(call);
        if (keys == null || !valid(keys.clientId.reveal()) || !valid(keys.clientSecret.reveal()))
          throw branch("defect", FailureKind.AUTHENTICATION);
      } catch (IOException | RuntimeException unavailable) {
        throw branch("defect", FailureKind.AUTHENTICATION);
      }
      JsonNode tokenBody = signedGet(keys, "/v1.0/token?grant_type=1", "");
      JsonNode result = resultObject(tokenBody);
      String token = TuyaResponse.string(result, "access_token");
      long expiry = integer(result, "expire_time");
      checkSuccess(tokenBody, true);
      if (!valid(token) || expiry <= 0) throw TuyaResponse.protocol();
      JsonNode deviceBody = signedGet(keys, "/v1.0/devices/" + input.deviceId, token);
      result = resultObject(deviceBody);
      String deviceId = TuyaResponse.string(result, "id"),
          name = TuyaResponse.string(result, "name"),
          category = TuyaResponse.string(result, "category"),
          productId = TuyaResponse.string(result, "product_id");
      JsonNode online = TuyaResponse.field(result, "online");
      if (online != null && !online.isNull() && !online.isBoolean()) throw TuyaResponse.protocol();
      long created = integer(result, "create_time"), updated = integer(result, "update_time");
      checkSuccess(deviceBody, false);
      if (!input.deviceId.equals(deviceId)
          || name.isEmpty()
          || online == null
          || !online.isBoolean()
          || created < 0
          || updated < 0) throw TuyaResponse.protocol();
      return QueryAttempt.branch(
          "found",
          new DeviceDetail(
              deviceId, name, online.booleanValue(), category, productId, created, updated),
          Receipt.empty(),
          null);
    } catch (FailureResponse issue) {
      Failure failure =
          new Failure(issue.kind, "tuya", "getDeviceDetails", "Tuya device details query failed");
      return issue.branch.isEmpty()
          ? QueryAttempt.retry(failure, issue.delay)
          : QueryAttempt.branch(
              issue.branch,
              new DeviceDetail("", "", false, "", "", 0, 0),
              Receipt.empty(),
              failure);
    }
  }

  private JsonNode signedGet(TuyaCredentials keys, String path, String token)
      throws FailureResponse {
    String nonce;
    try {
      byte[] bytes = client.nonce.get();
      if (bytes == null || bytes.length != 16) throw new IllegalStateException();
      nonce = hex(bytes, false);
    } catch (RuntimeException err) {
      throw branch("", FailureKind.AVAILABILITY);
    }
    String timestamp = Long.toString(client.clock.millis());
    String clientId = keys.clientId.reveal();
    String message = clientId + token + timestamp + nonce + "GET\n" + EMPTY_SHA256 + "\n\n" + path;
    try {
      Mac mac = Mac.getInstance("HmacSHA256");
      mac.init(
          new SecretKeySpec(
              keys.clientSecret.reveal().getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
      ProviderHttpRequest.Builder request =
          ProviderHttpRequest.newBuilder("GET", client.origin + path)
              .header("Client_id", clientId)
              .header("T", timestamp)
              .header("Nonce", nonce)
              .header("Sign_method", "HMAC-SHA256")
              .header("Sign", hex(mac.doFinal(message.getBytes(StandardCharsets.UTF_8)), true))
              .header("Accept", "application/json");
      if (!token.isEmpty()) request.header("Access_token", token);
      return TuyaResponse.fetch(client, request.build(), token.isEmpty());
    } catch (GeneralSecurityException error) {
      throw new IllegalStateException("HMAC-SHA256 is unavailable", error);
    }
  }

  private static boolean valid(String value) {
    return value != null && value.matches("[!-~]{1,512}");
  }

  private static String hex(byte[] bytes, boolean uppercase) {
    String digits = uppercase ? "0123456789ABCDEF" : "0123456789abcdef";
    StringBuilder text = new StringBuilder(bytes.length * 2);
    for (byte value : bytes)
      text.append(digits.charAt((value & 255) >>> 4)).append(digits.charAt(value & 15));
    return text.toString();
  }

  private static FailureResponse branch(String name, FailureKind kind) {
    return new FailureResponse(name, kind, Duration.ZERO);
  }

  private static void checkSuccess(JsonNode body, boolean token) throws FailureResponse {
    JsonNode success = TuyaResponse.field(body, "success");
    long code = integer(body, "code");
    if (success == null || !success.isBoolean()) throw TuyaResponse.protocol();
    if (success.booleanValue()) return;
    if (code == 500 || code == 1010) throw branch("", FailureKind.AVAILABILITY);
    if (!token && code == 1000) throw branch("notFound", FailureKind.NOT_FOUND);
    throw branch(
        "providerRejected", token ? FailureKind.AUTHENTICATION : FailureKind.PROVIDER_REJECTION);
  }

  private static JsonNode resultObject(JsonNode body) throws FailureResponse {
    JsonNode result = TuyaResponse.field(body, "result");
    if (result == null || result.isNull()) return TuyaClient.JSON.createObjectNode();
    if (!result.isObject()) throw TuyaResponse.protocol();
    return result;
  }

  private static long integer(JsonNode body, String field) throws FailureResponse {
    JsonNode value = TuyaResponse.field(body, field);
    if (value == null || value.isNull()) return 0;
    if (!value.isIntegralNumber() || !value.canConvertToLong()) throw TuyaResponse.protocol();
    return value.longValue();
  }
}
