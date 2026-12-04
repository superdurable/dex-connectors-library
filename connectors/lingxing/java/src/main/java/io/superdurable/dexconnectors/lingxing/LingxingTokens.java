// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;

final class LingxingTokens {
  private final LingxingClient client;
  private byte[] credentialHash;
  private String cachedToken;
  private Instant expiresAt;

  LingxingTokens(LingxingClient client) {
    this.client = client;
  }

  synchronized String resolve(String appId, String appSecret)
      throws LingxingResponse.FailureResponse {
    byte[] fingerprint = digest("SHA-256", appId + "\0" + appSecret);
    if (cachedToken != null
        && MessageDigest.isEqual(fingerprint, credentialHash)
        && client.clock.instant().isBefore(expiresAt)) return cachedToken;
    String boundary = "Lingxing-" + UUID.randomUUID();
    String body =
        part(boundary, "appId", appId)
            + part(boundary, "appSecret", appSecret)
            + "--"
            + boundary
            + "--\r\n";
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder(
                "POST", client.origin + "/api/auth-server/oauth/access-token")
            .header("Accept", "application/json")
            .header("Content-Type", "multipart/form-data; boundary=" + boundary)
            .body(body.getBytes(StandardCharsets.UTF_8))
            .build();
    JsonNode response = LingxingResponse.fetch(client, request, true);
    JsonNode data = LingxingResponse.field(response, "data");
    String token = "";
    if (data != null && !data.isNull()) {
      if (!data.isObject()) throw LingxingResponse.protocol();
      token = LingxingResponse.string(data, "access_token");
    }
    if (code(LingxingResponse.field(response, "code")) != 200)
      throw new LingxingResponse.FailureResponse(
          "providerRejected", FailureKind.AUTHENTICATION, Duration.ZERO);
    if (!printable(token)) throw LingxingResponse.protocol();
    long seconds = code(LingxingResponse.field(data, "expires_in"));
    if (seconds < 60 || seconds > 86400) throw LingxingResponse.protocol();
    credentialHash = fingerprint;
    cachedToken = token;
    expiresAt = client.clock.instant().plusSeconds(seconds - 30);
    return token;
  }

  private static String part(String boundary, String field, String value) {
    return "--"
        + boundary
        + "\r\nContent-Disposition: form-data; name=\""
        + field
        + "\"\r\n\r\n"
        + value
        + "\r\n";
  }

  static boolean printable(String value) {
    return value != null
        && !value.isEmpty()
        && value.length() <= 2048
        && value.chars().allMatch(c -> c > 32 && c < 127);
  }

  static long code(JsonNode value) throws LingxingResponse.FailureResponse {
    if (value == null) throw LingxingResponse.protocol();
    if (value.isNull()) return 0;
    if (value.isIntegralNumber() && value.canConvertToLong()) return value.longValue();
    if (value.isTextual() && value.textValue().matches("[+-]?[0-9]+")) {
      try {
        return Long.parseLong(value.textValue());
      } catch (NumberFormatException outsideRange) {
        throw LingxingResponse.protocol();
      }
    }
    throw LingxingResponse.protocol();
  }

  static byte[] digest(String algorithm, String value) {
    try {
      return MessageDigest.getInstance(algorithm).digest(value.getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException("Required signing algorithm unavailable", unavailable);
    }
  }
}
