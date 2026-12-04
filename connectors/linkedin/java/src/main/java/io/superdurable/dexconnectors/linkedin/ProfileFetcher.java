// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerRef;
import java.io.IOException;
import java.time.*;

final class ProfileFetcher {
  private final LinkedInClient client;
  private final Call credentialCall;
  private final Clock clock;

  ProfileFetcher(LinkedInClient client, ConnectionRef connection, Clock clock) {
    this.client = client;
    this.clock = clock;
    credentialCall =
        TriggerCredentialCalls.newTriggerCredentialCall(
            connection, new TriggerRef("linkedin", "profileChanged"));
  }

  ProfileCursor.Observation fetch(String token)
      throws IOException, InterruptedException, ProfileCursor.InvalidCursor {
    ProfileCursor previous = token == null ? null : ProfileCursor.parse(token);
    UserInfoResponse response;
    try {
      response = UserInfoResponse.read(client, credentialCall);
    } catch (UserInfoResponse.MissingCredential unavailable) {
      throw new IOException("LinkedIn authorization is unavailable or revoked");
    } catch (IOException | AddressRefusalException unavailable) {
      throw new IOException("LinkedIn UserInfo request could not reach LinkedIn");
    }
    if (response.body == null)
      throw new IOException("LinkedIn UserInfo response exceeds the configured size limit");
    if (response.status == 429)
      throw new RateLimited(ProviderHttp.parseRetryAfter(response.retryAfter, clock.instant()));
    if (response.status == 401)
      throw new IOException(
          "LinkedIn authorization is invalid or revoked; reconnect the connection");
    if (response.status == 403)
      throw new IOException(
          "LinkedIn authorization is forbidden or lacks the openid or profile scope");
    if (response.status < 200 || response.status >= 300)
      throw new IOException("LinkedIn UserInfo request returned HTTP " + response.status);
    ProfileClaims current;
    try {
      current = response.claims();
    } catch (IOException malformed) {
      throw new IOException("LinkedIn returned an invalid UserInfo response");
    }
    if (current == null)
      throw new IOException("LinkedIn returned a UserInfo response without a valid sub claim");
    return previous == null
        ? new ProfileCursor.Observation(ProfileCursor.seed(current), null)
        : previous.observe(current, OffsetDateTime.now(clock));
  }

  static final class RateLimited extends IOException {
    private static final long serialVersionUID = 1L;
    final Duration retryAfter;

    RateLimited(Duration delay) {
      super("LinkedIn rate limit was reached");
      retryAfter = delay;
    }
  }
}
