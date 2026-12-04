// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Qichacha's API 410 signing credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
        using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class QichachaCredentials {
    final SecretString appKey;
    final SecretString secretKey;

    /** Bind the private application key and its signing secret. */
    public QichachaCredentials(SecretString appKey, SecretString secretKey) {
        this.appKey = Objects.requireNonNull(appKey);
        this.secretKey = Objects.requireNonNull(secretKey);
    }
}
