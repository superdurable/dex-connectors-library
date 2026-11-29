// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** Private credentials for a single KF5 tenant. */
public final class KF5Credentials {
    final String subdomain;
    final SecretString email;
    final SecretString apiToken;

    /** Bind the tenant DNS label, agent email and private API token. */
    public KF5Credentials(String subdomain, SecretString email, SecretString apiToken) {
        this.subdomain = Objects.requireNonNull(subdomain);
        this.email = Objects.requireNonNull(email);
        this.apiToken = Objects.requireNonNull(apiToken);
    }
}
