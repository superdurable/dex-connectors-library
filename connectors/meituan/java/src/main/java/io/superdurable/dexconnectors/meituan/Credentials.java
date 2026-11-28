// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Meituan application credentials resolved at request time. */
public final class Credentials {
    /** Application key issued by Meituan. */
    public final String appKey;

    /** Application secret used locally to sign order-status queries. */
    public final SecretString secret;

    /** Bind an application key to its matching secret. */
    public Credentials(String appKey, SecretString secret) {
        this.appKey = Objects.requireNonNull(appKey);
        this.secret = Objects.requireNonNull(secret);
    }
}
