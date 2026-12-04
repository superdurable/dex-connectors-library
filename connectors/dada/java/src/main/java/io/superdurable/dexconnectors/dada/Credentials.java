// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** Dada application credentials resolved at request time. */
public final class Credentials {
  /** Printable ASCII application key. */
  public final String appKey;

  /** Application secret used locally to sign order-status queries. */
  public final SecretString appSecret;

  /** Decimal merchant identifier issued by Dada. */
  public final String sourceID;

  /** Bind an application key to its matching secret. */
  public Credentials(String appKey, SecretString appSecret, String sourceID) {
    this.sourceID = Objects.requireNonNull(sourceID);
    this.appKey = Objects.requireNonNull(appKey);
    this.appSecret = Objects.requireNonNull(appSecret);
  }
}
