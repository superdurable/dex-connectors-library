// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.annotation.*;

/** Identifies one queue in a virtual host. */
public final class GetQueueMetricsInput {
    /** Exact RabbitMQ virtual host. */
    public final String virtualHost;

    /** Exact queue name. */
    public final String name;

    /** Construct the GetQueueMetricsInput value. */
    @JsonCreator
    public GetQueueMetricsInput(
            @JsonProperty("virtualHost") String virtualHost, @JsonProperty("name") String name) {
        this.virtualHost = virtualHost == null ? "" : virtualHost;
        this.name = name == null ? "" : name;
    }
}
