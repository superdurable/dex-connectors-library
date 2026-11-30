// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.databind.JsonNode;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.Arrays;

final class AccessTokenCache {
  private byte[] fingerprint;
  private String token;
  private Instant refreshAt;

  synchronized String resolve(XiaoeTechClient client, XiaoeTechCredentials keys)
      throws XiaoeTechResponse.FailureResponse {
    byte[] identity;
    try {
      identity =
          MessageDigest.getInstance("SHA-256")
              .digest(
                  (keys.clientId + "\0" + keys.secretKey.reveal() + "\0" + keys.appId)
                      .getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException(unavailable);
    }
    if (token != null && Arrays.equals(identity, fingerprint) && Instant.now().isBefore(refreshAt))
      return token;
    String url =
        client.origin
            + "/token?app_id="
            + ListRootGoodsCategoriesQuery.escape(keys.appId)
            + "&client_id="
            + ListRootGoodsCategoriesQuery.escape(keys.clientId)
            + "&grant_type=client_credential&secret_key="
            + ListRootGoodsCategoriesQuery.escape(keys.secretKey.reveal());
    JsonNode body =
        XiaoeTechResponse.fetch(
            client,
            io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest.newBuilder(
                    "GET", url)
                .header("Accept", "application/json")
                .build(),
            true);
    Long code = XiaoeTechResponse.integer(body, "code");
    JsonNode data = XiaoeTechResponse.field(body, "data");
    if (code == null || (data != null && !data.isNull() && !data.isObject()))
      throw XiaoeTechResponse.protocol();
    if (data == null) data = XiaoeTechClient.JSON.createObjectNode();
    String access = XiaoeTechResponse.string(data, "access_token");
    Long lifetime = XiaoeTechResponse.integer(data, "expires_in");
    if (code != 0) throw XiaoeTechResponse.providerFailure(code, false);
    if (!ListRootGoodsCategoriesQuery.opaque(access)
        || lifetime == null
        || lifetime < 600
        || lifetime > 86400) throw XiaoeTechResponse.protocol();
    fingerprint = identity;
    token = access;
    refreshAt = Instant.now().plusSeconds(lifetime - 300);
    return token;
  }

  synchronized void invalidate(String rejectedToken) {
    if (rejectedToken.equals(token)) token = null;
  }
}
