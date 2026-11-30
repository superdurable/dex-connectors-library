// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.SecretString;

/** Product scope and access key resolved per call. */
public final class OneNetCredentials {
  /** Numeric OneNET user ID. */
  public final String userId;

  /** Base64-encoded access key for signing requests. */
  public final SecretString accessKey;

  /** Product containing the device. */
  public final String productId;

  /** Construct the OneNetCredentials value. */
  public OneNetCredentials(String userId, SecretString accessKey, String productId) {
    this.userId = userId;
    this.accessKey = accessKey;
    this.productId = productId;
  }
}
