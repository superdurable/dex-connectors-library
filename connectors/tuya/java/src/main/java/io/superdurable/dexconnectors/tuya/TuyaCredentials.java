// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Project credentials used to sign Tuya requests. */
public final class TuyaCredentials {
  /** Access ID for the Tuya cloud project. */
  public final SecretString clientId;

  /** Access secret used locally for HMAC signatures. */
  public final SecretString clientSecret;

  /** Construct the TuyaCredentials value. */
  public TuyaCredentials(SecretString clientId, SecretString clientSecret) {
    this.clientId = clientId;
    this.clientSecret = clientSecret;
  }
}
