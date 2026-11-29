// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Signing credentials resolved for each ECS request. */
public final class Credentials {
    /** Provider access key id. */
    public final SecretString accessKeyId;

    /** Provider secret access key. */
    public final SecretString secretAccessKey;

    /** Bind the access key ID and its signing secret. */
    public Credentials(SecretString accessKeyId, SecretString secretAccessKey) {
        this.accessKeyId = Objects.requireNonNull(accessKeyId);
        this.secretAccessKey = Objects.requireNonNull(secretAccessKey);
    }
}
