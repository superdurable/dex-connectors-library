// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Signing credentials resolved for each Step attempt. */
public final class LingxingCredentials {
  /** Lingxing application ID and signing key. */
  public final SecretString appId;

  /** Application secret used for token acquisition. */
  public final SecretString appSecret;

  /** Construct signing credentials resolved for each Step attempt. */
  public LingxingCredentials(SecretString appId, SecretString appSecret) {
    this.appId = appId;
    this.appSecret = appSecret;
  }
}
