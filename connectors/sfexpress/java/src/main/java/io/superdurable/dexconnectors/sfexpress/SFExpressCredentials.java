// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Project credentials used to sign SFExpress requests. */
public final class SFExpressCredentials {
  /** Partner ID issued for the SF Express application. */
  public final String partnerId;

  /** Secret checkword used to sign the route request. */
  public final SecretString checkword;

  /** Construct the SFExpressCredentials value. */
  public SFExpressCredentials(String partnerId, SecretString checkword) {
    this.partnerId = partnerId;
    this.checkword = checkword;
  }
}
