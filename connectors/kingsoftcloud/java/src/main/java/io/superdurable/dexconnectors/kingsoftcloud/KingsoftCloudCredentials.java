// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Signing credentials resolved for each Step attempt. */
public final class KingsoftCloudCredentials {
  /** Kingsoft Cloud access key ID. */
  public final SecretString accessKeyId;

  /** Kingsoft Cloud secret access key. */
  public final SecretString secretAccessKey;

  /** Construct signing credentials resolved for each Step attempt. */
  public KingsoftCloudCredentials(SecretString accessKeyId, SecretString secretAccessKey) {
    this.accessKeyId = accessKeyId;
    this.secretAccessKey = secretAccessKey;
  }
}
