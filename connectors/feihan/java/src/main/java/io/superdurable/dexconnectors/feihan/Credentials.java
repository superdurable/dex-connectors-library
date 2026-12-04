// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Feihan application credentials resolved at request time. */
public final class Credentials {
    /** A-prefixed project identifier. */
    public final String projectId;

    /** Project password hashed before transmission. */
    public final SecretString password;

    /** Signing secret paired with the project password. */
    public final SecretString keyStr;

    /** Bind the project identifier, password and signing secret. */
    public Credentials(String projectId, SecretString password, SecretString keyStr) {
        this.keyStr = Objects.requireNonNull(keyStr);
        this.projectId = Objects.requireNonNull(projectId);
        this.password = Objects.requireNonNull(password);
    }
}
