// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import java.io.IOException;
import java.time.Duration;

final class GetAuthenticatedProfileQuery
    implements Query<GetAuthenticatedProfileInput, AuthenticatedProfile> {
  private final LinkedInClient client;

  GetAuthenticatedProfileQuery(LinkedInClient client) {
    this.client = client;
  }

  public QueryDefinition definition() {
    return client.definition();
  }

  public QueryAttempt<AuthenticatedProfile> invoke(Call call, GetAuthenticatedProfileInput input)
      throws InterruptedException {
    UserInfoResponse response;
    try {
      response = UserInfoResponse.read(client, call);
    } catch (UserInfoResponse.MissingCredential unavailable) {
      return branch("defect", FailureKind.AUTHENTICATION, Receipt.empty());
    } catch (IOException | AddressRefusalException unavailable) {
      return QueryAttempt.retry(failure(FailureKind.AVAILABILITY), Duration.ZERO);
    }
    if (response.body == null)
      return branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, response.receipt);
    switch (response.status) {
      case 401:
        return branch("authorizationRevoked", FailureKind.AUTHENTICATION, response.receipt);
      case 403:
        return branch("insufficientScope", FailureKind.AUTHORIZATION, response.receipt);
      case 404:
        return branch("notFound", FailureKind.NOT_FOUND, response.receipt);
      case 429:
        return QueryAttempt.retry(failure(FailureKind.RATE_LIMIT), response.queryRetryDelay());
      default:
        if (response.status >= 500)
          return QueryAttempt.retry(failure(FailureKind.AVAILABILITY), Duration.ZERO);
        if (response.status < 200 || response.status >= 300)
          return branch("providerRejected", FailureKind.PROVIDER_REJECTION, response.receipt);
    }
    ProfileClaims claims;
    try {
      claims = response.claims();
    } catch (IOException invalid) {
      claims = null;
    }
    if (claims == null) return branch("invalidResponse", FailureKind.PROTOCOL, response.receipt);
    if (!claims.emailVerified || claims.email.isEmpty())
      return branch("verifiedEmailRequired", FailureKind.AUTHENTICATION, response.receipt);
    return QueryAttempt.branch(
        "profileLoaded",
        new AuthenticatedProfile(
            claims.subject,
            claims.name,
            claims.givenName,
            claims.familyName,
            claims.pictureUrl,
            claims.locale,
            claims.email),
        response.receipt);
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "linkedin", "getAuthenticatedProfile", "LinkedIn profile request failed");
  }

  private static QueryAttempt<AuthenticatedProfile> branch(
      String name, FailureKind kind, Receipt receipt) {
    return QueryAttempt.branch(
        name, new AuthenticatedProfile("", "", "", "", "", "", ""), receipt, failure(kind));
  }
}
