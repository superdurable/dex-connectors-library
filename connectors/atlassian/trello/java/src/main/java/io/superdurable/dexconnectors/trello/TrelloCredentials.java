// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Application API key and user token for a Trello connection. */
public final class TrelloCredentials {
    final SecretString apiKey;
    final SecretString token;

    /** Construct credentials using protected values kept outside Flow state. */
    public TrelloCredentials(SecretString apiKey, SecretString token) {
        this.apiKey = Objects.requireNonNull(apiKey);
        this.token = Objects.requireNonNull(token);
    }
}
