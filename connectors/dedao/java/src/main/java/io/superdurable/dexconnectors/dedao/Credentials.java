// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Paired Get Note OpenAPI credentials resolved together for each request. */
public final class Credentials {
    /** Secret API key belonging to the application. */
    public final SecretString apiKey;

    /** Secret client ID issued alongside the API key. */
    public final SecretString clientID;

    /** Bind both secrets from one application. */
    public Credentials(SecretString apiKey, SecretString clientID) {
        this.apiKey = Objects.requireNonNull(apiKey);
        this.clientID = Objects.requireNonNull(clientID);
    }
}
