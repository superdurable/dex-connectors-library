// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** Authorized shop credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class YouzanCredentials {
  final SecretString accessToken;

  /** Bind the private shop access token. */
  public YouzanCredentials(SecretString accessToken) {
    this.accessToken = Objects.requireNonNull(accessToken);
  }
}
