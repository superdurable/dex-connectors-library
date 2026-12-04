// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Youdao application credentials resolved at request time. */
public final class Credentials {
    /** Printable ASCII application key. */
    public final String appKey;

    /** Application secret used locally to sign translation requests. */
    public final SecretString appSecret;

    /** Bind an application key to its matching secret. */
    public Credentials(String appKey, SecretString appSecret) {
        this.appKey = Objects.requireNonNull(appKey);
        this.appSecret = Objects.requireNonNull(appSecret);
    }
}
