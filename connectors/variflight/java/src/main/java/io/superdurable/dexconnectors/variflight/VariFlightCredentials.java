// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** DataWorks partner credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class VariFlightCredentials {
  final SecretString appID;
  final SecretString appSecurity;

  /** Bind the private application key and its signing secret. */
  public VariFlightCredentials(SecretString appID, SecretString appSecurity) {
    this.appID = Objects.requireNonNull(appID);
    this.appSecurity = Objects.requireNonNull(appSecurity);
  }
}
