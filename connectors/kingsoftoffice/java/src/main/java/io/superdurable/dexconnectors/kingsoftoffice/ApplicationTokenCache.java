// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.Arrays;

final class ApplicationTokenCache {
  private byte[] fingerprint;
  private String token;
  private Instant expires;

  synchronized String resolve(WpsClient client, WpsCredentials credentials)
      throws WpsResponse.FailureResponse {
    String id = credentials.appId, key = credentials.appKey.reveal();
    byte[] identity;
    try {
      identity =
          MessageDigest.getInstance("SHA-256")
              .digest((id + "\0" + key).getBytes(StandardCharsets.UTF_8));
    } catch (NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException(unavailable);
    }
    if (token != null
        && Arrays.equals(identity, fingerprint)
        && Instant.now().plusSeconds(300).isBefore(expires)) return token;
    String body =
        "client_id="
            + ListFolderFilesQuery.escape(id, false)
            + "&client_secret="
            + ListFolderFilesQuery.escape(key, false)
            + "&grant_type=client_credentials";
    WpsResponse response =
        WpsResponse.fetch(
            client,
            ProviderHttpRequest.newBuilder("POST", client.origin + "/oauth2/token")
                .header("Accept", "application/json")
                .header("Content-Type", "application/x-www-form-urlencoded")
                .body(body.getBytes(StandardCharsets.US_ASCII))
                .build());
    String access = WpsResponse.string(response.wire, "access_token"),
        type = WpsResponse.string(response.wire, "token_type");
    Long lifetime = WpsResponse.integer(response.wire, "expires_in"),
        code = WpsResponse.integer(response.wire, "code");
    if (code != null && code != 0)
      throw new WpsResponse.FailureResponse(
          "providerRejected", FailureKind.AUTHENTICATION, Duration.ZERO);
    if (access.isEmpty()
        || !ProviderHttp.isHeaderSafeCredential(access)
        || access.indexOf(' ') >= 0
        || lifetime == null
        || lifetime < 360
        || lifetime > 86400
        || !type.equalsIgnoreCase("bearer")) throw WpsResponse.protocol();
    token = access;
    fingerprint = identity;
    expires = Instant.now().plusSeconds(lifetime);
    return token;
  }
}
