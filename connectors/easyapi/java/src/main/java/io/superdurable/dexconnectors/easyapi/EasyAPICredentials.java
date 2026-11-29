// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Service key pair resolved for each invoicing query. */
public final class EasyAPICredentials {
    final SecretString appKey;
    final SecretString appSecret;

    /** Bind the private key and secret for an authorized invoicing company. */
    public EasyAPICredentials(SecretString appKey, SecretString appSecret) {
        this.appKey = Objects.requireNonNull(appKey);
        this.appSecret = Objects.requireNonNull(appSecret);
    }
}
