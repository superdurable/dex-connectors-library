// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Merchant identity and RSA signing key resolved at each Step attempt. */
public final class LianLianPayCredentials {
  /** The merchant identifier containing 16 to 18 decimal digits. */
  public final String merchantId;

  /** The unencrypted RSA private key in PKCS#1 or PKCS#8 PEM format. */
  public final SecretString privateKey;

  /** Bind the signing key to its merchant account. */
  public LianLianPayCredentials(String merchantId, SecretString privateKey) {
    this.merchantId = merchantId;
    this.privateKey = privateKey;
  }
}
