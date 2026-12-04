// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** SMS application credentials resolved for each balance query. */
public final class SubmailCredentials {
    final String appId;
    final SecretString appKey;

    /** Bind the SMS application identifier and its protected AppKey. */
    public SubmailCredentials(String appId, SecretString appKey) {
        this.appId = Objects.requireNonNull(appId);
        this.appKey = Objects.requireNonNull(appKey);
    }
}
