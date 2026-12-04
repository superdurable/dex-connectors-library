// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.Objects;

/** RabbitMQ Management API basic credentials resolved on each Step attempt. */
public final class RabbitMQCredentials {
    final String username;
    final SecretString password;

    /** Create credentials for the specified RabbitMQ user. */
    public RabbitMQCredentials(String username, SecretString password) {
        this.username = Objects.requireNonNull(username);
        this.password = Objects.requireNonNull(password);
    }
}
