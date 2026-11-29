// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Instance-specific origin and token resolved for each TDengine Cloud request. */
public final class Credentials {
    /** HTTPS origin of the TDengine Cloud instance. */
    public final SecretString cloudUrl;

    /** Secret REST token, resolved before each request. */
    public final SecretString cloudToken;

    /** Bind the paired database credentials. */
    public Credentials(SecretString cloudUrl, SecretString cloudToken) {
        this.cloudUrl = cloudUrl;
        this.cloudToken = cloudToken;
    }
}
