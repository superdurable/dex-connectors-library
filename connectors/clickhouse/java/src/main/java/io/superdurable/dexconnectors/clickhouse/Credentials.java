// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import io.superdurable.dexconnectors.sdk.SecretString;

/** HTTP credentials for a database user with SELECT access to the requested system tables. */
public final class Credentials {
    /** Nonsecret database user name. */
    public final String username;

    /** Secret password, resolved before each request. */
    public final SecretString password;

    /** Bind the paired database credentials. */
    public Credentials(String username, SecretString password) {
        this.username = username;
        this.password = password;
    }
}
