// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Signing credentials resolved for each Step attempt. */
public final class QiyuesuoCredentials {
  /** Application access token. */
  public final SecretString appToken;

  /** Shared request signing key. */
  public final SecretString appSecret;

  /** Construct signing credentials resolved for each Step attempt. */
  public QiyuesuoCredentials(SecretString appToken, SecretString appSecret) {
    this.appToken = appToken;
    this.appSecret = appSecret;
  }
}
