// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Private application credentials resolved on every Step attempt. */
public final class WeimobCredentials {
  /** Self-use application identifier. */
  public final String clientId;

  /** Private application secret. */
  public final SecretString clientSecret;

  /** Optional decimal shop ID. Empty selects the application's single authorized store. */
  public final String shopId;

  /** Bind a self-use application and its optional store selection. */
  public WeimobCredentials(String clientId, SecretString clientSecret, String shopId) {
    this.clientId = clientId;
    this.clientSecret = clientSecret;
    this.shopId = shopId == null ? "" : shopId;
  }
}
