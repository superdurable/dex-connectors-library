// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Merchant credentials resolved for each signed industry query. */
public final class ShixisengCredentials {
    final SecretString appID;
    final SecretString appSecret;

    /** Bind the merchant APP_ID and APP_SECRET issued during onboarding. */
    public ShixisengCredentials(SecretString appID, SecretString appSecret) {
        this.appID = Objects.requireNonNull(appID);
        this.appSecret = Objects.requireNonNull(appSecret);
    }
}
