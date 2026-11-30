// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Private application credentials resolved on every Step attempt. */
public final class XiaoeTechCredentials {
  /** API client identifier. */
  public final String clientId;

  /** Private application secret. */
  public final SecretString secretKey;

  /** Application ID for the store. */
  public final String appId;

  /** Bind the store application, API client and secret key. */
  public XiaoeTechCredentials(String clientId, SecretString secretKey, String appId) {
    this.clientId = clientId;
    this.secretKey = secretKey;
    this.appId = appId == null ? "" : appId;
  }
}
