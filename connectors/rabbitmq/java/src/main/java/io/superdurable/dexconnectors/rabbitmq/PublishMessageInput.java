// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.annotation.*;

/** UTF-8 message and exchange routing information. */
public final class PublishMessageInput {
    /** Exact RabbitMQ virtual host. */
    public final String virtualHost;

    /** Exchange name. Empty selects the default exchange. */
    public final String exchange;

    /** Routing key or default-exchange queue name. */
    public final String routingKey;

    /** UTF-8 message of at most one MiB. */
    public final String payload;

    /** Construct the PublishMessageInput value. */
    @JsonCreator
    public PublishMessageInput(
            @JsonProperty("virtualHost") String virtualHost,
            @JsonProperty("exchange") String exchange,
            @JsonProperty("routingKey") String routingKey,
            @JsonProperty("payload") String payload) {
        this.virtualHost = virtualHost == null ? "" : virtualHost;
        this.exchange = exchange == null ? "" : exchange;
        this.routingKey = routingKey == null ? "" : routingKey;
        this.payload = payload == null ? "" : payload;
    }
}
