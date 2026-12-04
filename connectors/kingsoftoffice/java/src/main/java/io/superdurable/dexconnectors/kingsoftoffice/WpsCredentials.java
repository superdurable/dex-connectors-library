// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** WPS application credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class WpsCredentials {
  final String appId;
  final SecretString appKey;

  /** Bind the application ID and private application key. */
  public WpsCredentials(String appId, SecretString appKey) {
    this.appId = Objects.requireNonNull(appId);
    this.appKey = Objects.requireNonNull(appKey);
  }
}
