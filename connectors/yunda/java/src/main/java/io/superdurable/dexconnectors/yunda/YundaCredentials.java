// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Private application and Baima credentials resolved on each Step attempt. */
public final class YundaCredentials {
  /** Open Platform application key. */
  public final SecretString appKey;

  /** Open Platform signing secret. */
  public final SecretString appSecret;

  /** Baima partner identifier. */
  public final SecretString partnerID;

  /** Baima account secret. */
  public final SecretString baimaSecret;

  /** Bind the Open Platform application and Baima account. */
  public YundaCredentials(
      SecretString appKey,
      SecretString appSecret,
      SecretString partnerID,
      SecretString baimaSecret) {
    this.appKey = appKey;
    this.appSecret = appSecret;
    this.partnerID = partnerID;
    this.baimaSecret = baimaSecret;
  }
}
