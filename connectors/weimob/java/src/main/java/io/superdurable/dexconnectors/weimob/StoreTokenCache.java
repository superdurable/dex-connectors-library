// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.databind.JsonNode;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.Arrays;

final class StoreTokenCache {
  private byte[] fingerprint;
  private String token;
  private Instant refreshAt;

  synchronized String resolve(WeimobClient client, WeimobCredentials keys)
      throws WeimobResponse.FailureResponse {
    byte[] identity;
    try {
      identity =
          MessageDigest.getInstance("SHA-256")
              .digest(
                  (keys.clientId + "\0" + keys.clientSecret.reveal() + "\0" + keys.shopId)
                      .getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException(unavailable);
    }
    if (token != null && Arrays.equals(identity, fingerprint) && Instant.now().isBefore(refreshAt))
      return token;
    String url =
        client.origin
            + "/fuwu/b/oauth2/token?client_id="
            + GetStoreBasicQuery.escape(keys.clientId)
            + "&client_secret="
            + GetStoreBasicQuery.escape(keys.clientSecret.reveal())
            + "&grant_type=client_credentials";
    if (!keys.shopId.isEmpty())
      url += "&shop_id=" + keys.shopId + "&shop_type=business_operation_system_id";
    JsonNode body = WeimobResponse.fetch(client, GetStoreBasicQuery.request(url).build(), true);
    String access = WeimobResponse.string(body, "access_token");
    Long lifetime = WeimobResponse.integer(body, "expires_in");
    if (!WeimobResponse.string(body, "error").isEmpty()) throw WeimobResponse.rejected();
    if (!GetStoreBasicQuery.opaque(access)
        || lifetime == null
        || lifetime < 120
        || lifetime > 604800) throw WeimobResponse.protocol();
    fingerprint = identity;
    token = access;
    refreshAt = Instant.now().plusSeconds(lifetime - 60);
    return token;
  }
}
