// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.time.Duration;

final class UserInfoResponse {
  final int status;
  final String retryAfter;
  final Receipt receipt;
  final byte[] body;
  private final SecretString accessToken;

  private UserInfoResponse(
      int status, String retryAfter, Receipt receipt, byte[] body, String accessToken) {
    this.status = status;
    this.retryAfter = retryAfter;
    this.receipt = receipt;
    this.body = body;
    this.accessToken = new SecretString(accessToken);
  }

  static UserInfoResponse read(LinkedInClient client, Call call)
      throws IOException, InterruptedException, MissingCredential {
    LinkedInCredentials credential;
    try {
      credential = client.accessCredentials(call);
    } catch (IOException | RuntimeException unavailable) {
      throw new MissingCredential();
    }
    String token = accessToken(credential);
    UserInfoResponse response = request(client, token);
    if (response.status != 401 || response.body == null || !client.canRefreshRejectedToken())
      return response;
    try {
      token = accessToken(client.renewRejectedToken(call));
    } catch (IOException | RuntimeException | MissingCredential unavailable) {
      return response;
    }
    return request(client, token);
  }

  private static String accessToken(LinkedInCredentials credential) throws MissingCredential {
    if (credential == null
        || credential.accessToken.reveal().isEmpty()
        || !ProviderHttp.isHeaderSafeCredential(credential.accessToken.reveal()))
      throw new MissingCredential();
    return credential.accessToken.reveal();
  }

  private static UserInfoResponse request(LinkedInClient client, String token) throws IOException {
    try (ProviderHttpResponse result = client.requestUserInfo(token)) {
      ProviderHttpHeaders headers = result.getHeaders();
      String id = "";
      for (String name : new String[] {"X-LI-UUID", "X-RestLi-Id", "X-Request-Id"}) {
        String candidate = headers.first(name);
        if (candidate != null
            && candidate.trim().matches("[A-Za-z0-9_.:/-]{1,128}")
            && !candidate.contains(token)) {
          id = candidate.trim();
          break;
        }
      }
      byte[] bytes;
      try {
        bytes = result.readBoundedBody(client.byteLimit());
      } catch (BodyTooLargeException tooLarge) {
        bytes = null;
      }
      return new UserInfoResponse(
          result.getStatusCode(),
          headers.first("Retry-After"),
          Receipt.newBuilder().providerRequestId(id).build(),
          bytes,
          token);
    }
  }

  ProfileClaims claims() throws IOException {
    ProfileClaims profile = UserInfoClaims.decode(body);
    if (profile != null) {
      for (String value :
          new String[] {
            profile.subject,
            profile.name,
            profile.givenName,
            profile.familyName,
            profile.email,
            profile.pictureUrl,
            profile.locale
          }) {
        if (value.contains(accessToken.reveal()))
          throw new IOException("Invalid LinkedIn UserInfo response");
      }
    }
    return profile;
  }

  Duration queryRetryDelay() {
    try {
      long seconds = Long.parseLong(retryAfter);
      if (seconds > 0) return Duration.ofSeconds(seconds);
    } catch (NumberFormatException invalid) {
    }
    return Duration.ofMinutes(1);
  }

  static final class MissingCredential extends Exception {
    private static final long serialVersionUID = 1L;
  }
}
