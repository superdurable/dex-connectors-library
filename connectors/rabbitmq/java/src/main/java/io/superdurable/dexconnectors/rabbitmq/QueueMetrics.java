// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.annotation.*;

/** Current queue identity and statistics. */
public final class QueueMetrics {
    /** Exact RabbitMQ virtual host. */
    public final String virtualHost;

    /** Exact queue name. */
    public final String name;

    /** Total message count. */
    public final long messages;

    /** Consumer count. */
    public final long consumers;

    /** Current RabbitMQ queue state. */
    public final String state;

    /** Construct the QueueMetrics value. */
    @JsonCreator
    public QueueMetrics(
            @JsonProperty("virtualHost") String virtualHost,
            @JsonProperty("name") String name,
            @JsonProperty("messages") long messages,
            @JsonProperty("consumers") long consumers,
            @JsonProperty("state") String state) {
        this.virtualHost = virtualHost == null ? "" : virtualHost;
        this.name = name == null ? "" : name;
        this.messages = messages;
        this.consumers = consumers;
        this.state = state == null ? "" : state;
    }
}
