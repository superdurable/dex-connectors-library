// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Application credentials resolved for each Jushuitan shop query. */
public final class Credentials {
    /** Provider app key. */
    public final SecretString appKey;

    /** Provider app secret. */
    public final SecretString appSecret;

    /** Provider access token. */
    public final SecretString accessToken;

    /** Bind matching credentials for this merchant application. */
    public Credentials(SecretString appKey, SecretString appSecret, SecretString accessToken) {
        this.appKey = Objects.requireNonNull(appKey);
        this.appSecret = Objects.requireNonNull(appSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
    }
}
