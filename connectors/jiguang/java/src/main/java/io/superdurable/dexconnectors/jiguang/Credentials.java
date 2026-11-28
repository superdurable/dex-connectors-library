// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import io.superdurable.dexconnectors.sdk.SecretString;

/** JPush application credentials resolved at the start of each query attempt. */
public final class Credentials {
    /** Application key used as the HTTP Basic username. */
    public final String appKey;

    /** Master secret paired with the application key. */
    public final SecretString masterSecret;

    /** Bind a JPush application key to its secret. */
    public Credentials(String appKey, SecretString masterSecret) {
        this.appKey = appKey;
        this.masterSecret = masterSecret;
    }
}
