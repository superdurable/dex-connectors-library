// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Signing credentials resolved for each Step attempt. */
public final class UseasyCredentials {
  /** Decimal application identifier. */
  public final SecretString appId;

  /** Shared request signing key. */
  public final SecretString secretKey;

  /** Construct signing credentials resolved for each Step attempt. */
  public UseasyCredentials(SecretString appId, SecretString secretKey) {
    this.appId = appId;
    this.secretKey = secretKey;
  }
}
