// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** Airtable account credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class AirtableCredentials {
  final SecretString personalAccessToken;

  /** Bind the private personal API token. */
  public AirtableCredentials(SecretString personalAccessToken) {
    this.personalAccessToken = Objects.requireNonNull(personalAccessToken);
  }
}
