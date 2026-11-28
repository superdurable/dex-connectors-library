// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Application credentials resolved for each Wangdian shop query. */
public final class Credentials {
    /** Provider sid. */
    public final SecretString sid;

    /** Provider app key. */
    public final SecretString appKey;

    /** Provider app secret. */
    public final SecretString appSecret;

    /** Bind matching credentials for this merchant application. */
    public Credentials(SecretString sid, SecretString appKey, SecretString appSecret) {
        this.sid = Objects.requireNonNull(sid);
        this.appKey = Objects.requireNonNull(appKey);
        this.appSecret = Objects.requireNonNull(appSecret);
    }
}
