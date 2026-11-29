// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Signing credentials resolved for each ECS request. */
public final class Credentials {
    /** Provider access key id. */
    public final SecretString accessKeyId;

    /** Provider access key secret. */
    public final SecretString accessKeySecret;

    /** Bind the access key ID and its signing secret. */
    public Credentials(SecretString accessKeyId, SecretString accessKeySecret) {
        this.accessKeyId = Objects.requireNonNull(accessKeyId);
        this.accessKeySecret = Objects.requireNonNull(accessKeySecret);
    }
}
